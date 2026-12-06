"""Publish complete cached bytes and calendar-format generations safely."""

import json
import os
from contextlib import contextmanager
from shutil import copy2, rmtree
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from time import sleep

from filelock import FileLock


def atomic_write_bytes(path, content):
    """Use a unique sibling temporary file so concurrent writers cannot collide."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with NamedTemporaryFile(
            dir=path.parent, prefix=f".{path.name}.", suffix=".tmp", delete=False
        ) as stream:
            temporary = Path(stream.name)
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        for attempt in range(4):
            try:
                temporary.replace(path)
                break
            except PermissionError as error:
                if getattr(error, "winerror", None) not in (5, 32, 33) or attempt == 3:
                    raise
                sleep(0.025 * 2**attempt)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def publish_calendar_frames(frames, directory):
    """Stage every format and replace each file without removing its old path.

    Restore the prior formats if a replacement raises.
    """
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    targets = [
        directory / f"{name}.{ext}" for name in frames for ext in ("csv", "parquet")
    ]
    with TemporaryDirectory(dir=directory, prefix=".calendar-stage-") as temporary:
        staging = Path(temporary)
        for name, frame in frames.items():
            frame.to_csv(
                staging / f"{name}.csv",
                index=False,
                date_format="%Y-%m-%d",
                lineterminator="\n",
            )
            frame.to_parquet(staging / f"{name}.parquet", index=False)
        publish_staged_files(staging, directory, [target.name for target in sorted(targets, key=lambda path: path.suffix == ".csv")])


def restore_publication(directory, backup):
    """Roll back an unfinished batch before any of its files are read."""
    journal = backup / "journal.json"
    if journal.exists():
        for name in json.loads(journal.read_text()):
            previous = backup / "files" / name
            target = directory / name
            if previous.exists():
                atomic_write_bytes(target, previous.read_bytes())
            else:
                target.unlink(missing_ok=True)
        journal.unlink()
    if backup.exists():
        rmtree(backup)


@contextmanager
def published_files(directory):
    """Hold a stable set of published files for a read or write."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    with FileLock(str(directory / ".publish.lock")):
        restore_publication(directory, directory / ".publish-recovery")
        yield


def publish_staged_files(staging, directory, names):
    """Publish a batch with a rollback journal that survives termination."""
    directory = Path(directory)
    with published_files(directory):
        backup = directory / ".publish-recovery"
        files = backup / "files"
        files.mkdir(parents=True)
        journal = backup / "journal.json"
        for name in names:
            if (directory / name).exists():
                copy2(directory / name, files / name)
        atomic_write_bytes(journal, json.dumps(names).encode())
        try:
            for name in names:
                (staging / name).replace(directory / name)
        except BaseException:
            restore_publication(directory, backup)
            raise
        journal.unlink()
        rmtree(backup)
