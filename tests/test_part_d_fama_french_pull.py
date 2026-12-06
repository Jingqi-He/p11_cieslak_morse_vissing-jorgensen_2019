"""Check the download-if-missing task for Ken French's daily factor file."""

import hashlib
import io
import json
import zipfile

import pytest

import pull_fama_french as pf

SAMPLE = (
    "This file was created using the 202609 CRSP database.\n"
    "\n"
    ",Mkt-RF,SMB,HML,RF\n"
    "20260928,   0.51,  -0.10,   0.20,   0.016\n"
    "20260929,  -0.32,   0.05,  -0.11,   0.016\n"
    "20260930,   0.12,   0.02,   0.03,   0.016\n"
    "\n"
    "Copyright 2026 Eugene F. Fama and Kenneth R. French\n"
)


def _zip(member="F-F_Research_Data_Factors_daily.CSV", text=SAMPLE):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr(member, text)
    return buffer.getvalue()


class _Response:
    def __init__(self, content):
        self.content = content

    def raise_for_status(self):
        pass


class _Session:
    def __init__(self, content):
        self.content, self.calls = content, 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def get(self, url, timeout):
        assert url == pf.FACTORS_URL
        self.calls += 1
        return _Response(self.content)


def test_missing_file_is_downloaded_validated_and_recorded(tmp_path):
    session = _Session(_zip())
    target = pf.pull_fama_french(tmp_path, session_factory=lambda: session)
    assert target == tmp_path / "raw" / "F-F_Research_Data_Factors_daily.csv"
    assert target.read_text() == SAMPLE
    manifest = json.loads((target.parent / pf.MANIFEST_NAME).read_text())
    assert manifest["sha256"] == hashlib.sha256(SAMPLE.encode()).hexdigest()
    assert (manifest["first_date"], manifest["last_date"], manifest["rows"]) == (
        "2026-09-28", "2026-09-30", 3,
    )
    assert session.calls == 1


def test_an_existing_file_is_never_replaced(tmp_path):
    target = tmp_path / "raw" / "F-F_Research_Data_Factors_daily.csv"
    target.parent.mkdir(parents=True)
    target.write_text("chosen vintage")
    session = _Session(_zip())
    pf.pull_fama_french(tmp_path, session_factory=lambda: session)
    assert target.read_text() == "chosen vintage"
    assert session.calls == 0  # not even downloaded


def test_unexpected_download_writes_nothing(tmp_path):
    with pytest.raises(ValueError, match="Expected one"):
        pf.pull_fama_french(tmp_path, session_factory=lambda: _Session(_zip(member="other.csv")))
    with pytest.raises(ValueError, match="no dated rows"):
        pf.pull_fama_french(tmp_path, session_factory=lambda: _Session(_zip(text="not factors\n,Mkt-RF,RF\n")))
    raw = tmp_path / "raw"
    assert not [p for p in raw.iterdir() if not p.name.startswith(".")]


def test_doit_downloads_before_figure1_and_part_d():
    import dodo

    target = dodo.task_fama_french_factors()["targets"][0]
    assert target == pf.factors_path(dodo.DATA)
    # Listing the file as a dependency makes doit run the download first.
    for task in (dodo.task_figure1(), dodo.task_part_d()):
        assert target in task["file_dep"]
    assert "clean" not in dodo.task_fama_french_factors()  # doit clean keeps the data
