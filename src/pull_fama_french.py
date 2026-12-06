"""Download Ken French's daily Fama-French factors when the file is missing.

Part B (Figure 1) and Part D read ``_data/raw/F-F_Research_Data_Factors_daily.csv``.
With this task, ``doit`` fetches it from the Kenneth R. French Data Library when
it is not there, so a fresh clone builds without manual downloads.

A file that is already in place is never replaced, so a deliberately chosen
vintage stays fixed. To move to the current vintage, delete the CSV and rerun
``doit``. Each download is validated with Part B's ``read_daily_factors``
before it is written, and ``F-F_Research_Data_Factors_daily_manifest.json``
next to it records the source, download time, checksum and date coverage.
"""

import hashlib
import io
import json
import zipfile
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from atomic_io import atomic_write_bytes
from clean_fama_french import read_daily_factors
from settings import config

FACTORS_URL = (
    "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
    "F-F_Research_Data_Factors_daily_CSV.zip"
)
FACTORS_NAME = "F-F_Research_Data_Factors_daily.csv"
MANIFEST_NAME = "F-F_Research_Data_Factors_daily_manifest.json"
RETRY = {"total": 3, "backoff_factor": 1, "status_forcelist": (429, 500, 502, 503, 504)}


def factors_path(data_dir=None):
    """Where Part B and Part D expect the daily factor file."""
    data_dir = Path(data_dir) if data_dir is not None else config("DATA_DIR")
    return data_dir / "raw" / FACTORS_NAME


def download_session():
    """HTTP session that retries transient failures with backoff."""
    session = requests.Session()
    session.mount("https://", HTTPAdapter(max_retries=Retry(**RETRY)))
    return session


def extract_factors_csv(zip_bytes):
    """Return the daily factor CSV from the library's ZIP (member name case varies)."""
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as archive:
        members = [n for n in archive.namelist() if Path(n).name.lower() == FACTORS_NAME.lower()]
        if len(members) != 1:
            raise ValueError(
                f"Expected one {FACTORS_NAME} in the download, found {archive.namelist()}"
            )
        return archive.read(members[0])


def pull_fama_french(data_dir=None, session_factory=download_session):
    """Download, validate and write the factor file unless it already exists."""
    target = factors_path(data_dir)
    if target.exists():
        print(f"Using the existing factor file {target}; delete it to download a newer vintage.")
        return target

    with session_factory() as session:
        response = session.get(FACTORS_URL, timeout=60)
        response.raise_for_status()
    content = extract_factors_csv(response.content)

    # Validate with Part B's reader before anything is written in place.
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent, prefix=".factors-check-") as tmp:
        candidate = Path(tmp) / FACTORS_NAME
        candidate.write_bytes(content)
        factors = read_daily_factors(candidate)

    manifest = {
        "source": FACTORS_URL,
        "downloaded_at_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "sha256": hashlib.sha256(content).hexdigest(),
        "first_date": f"{factors.index.min():%Y-%m-%d}",
        "last_date": f"{factors.index.max():%Y-%m-%d}",
        "rows": len(factors),
    }
    atomic_write_bytes(target.with_name(MANIFEST_NAME), (json.dumps(manifest, indent=2) + "\n").encode())
    atomic_write_bytes(target, content)
    print(f"Downloaded daily factors through {manifest['last_date']} to {target}.")
    return target


if __name__ == "__main__":
    pull_fama_french()
