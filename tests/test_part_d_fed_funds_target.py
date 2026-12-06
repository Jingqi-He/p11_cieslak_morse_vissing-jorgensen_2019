"""Check the fed funds target pull, stitching and announcement re-dating."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import pull_fed_funds_target as pt


@pytest.mark.parametrize("date_header", ["DATE", "observation_date"])
def test_parse_fred_csv_handles_header_and_missing(date_header):
    text = f"{date_header},DFEDTAR\n2008-12-12,1.00\n2008-12-13,.\n2008-12-15,1.00\n"
    s = pt.parse_fred_csv(text, "DFEDTAR")
    assert list(s.index) == list(pd.to_datetime(["2008-12-12", "2008-12-15"]))
    assert s.index.name == "date"
    assert s.dtype == float


def test_parse_fred_csv_rejects_malformed_values():
    text = "observation_date,DFEDTAR\n2008-12-12,1.00\n2008-12-13,n/a\n2008-12-15,1.00\n"
    with pytest.raises(ValueError, match=r"non-numeric DFEDTAR values.*'n/a' on 2008-12-13"):
        pt.parse_fred_csv(text, "DFEDTAR")


def test_parse_fred_csv_allows_only_the_documented_missing_marker():
    text = "observation_date,DFEDTAR\n2008-12-12,1.00\n2008-12-13,.\n2008-12-14,\n2008-12-15,0.75\n"
    s = pt.parse_fred_csv(text, "DFEDTAR")
    assert s.tolist() == [1.0, 0.75]


def test_parse_fred_csv_wrong_series_raises():
    with pytest.raises(ValueError, match="not found"):
        pt.parse_fred_csv("DATE,DFEDTARU\n2009-01-01,0.25\n", "DFEDTAR")


def _series(pairs, name):
    idx = pd.to_datetime([d for d, _ in pairs])
    return pd.Series([v for _, v in pairs], index=idx, name=name)


@pytest.fixture
def pieces():
    point = _series([("2008-12-12", 1.0), ("2008-12-15", 1.0)], "DFEDTAR")
    upper = _series(
        [("2008-12-16", 0.25), ("2015-12-16", 0.25), ("2015-12-17", 0.50)], "U"
    )
    lower = _series(
        [("2008-12-16", 0.00), ("2015-12-16", 0.00), ("2015-12-17", 0.25)], "L"
    )
    return point, upper, lower


def test_build_target_series_stitches_and_fills(pieces):
    df = pt.build_target_series(*pieces)
    assert df.index.freq == "D" or pd.infer_freq(df.index) == "D"
    assert df.loc["2008-12-13", "target"] == 1.0  # weekend filled forward
    assert df.loc["2008-12-15", "regime"] == "point"
    assert df.loc["2008-12-16", "regime"] == "range"
    assert df.loc["2008-12-16", "target"] == pytest.approx(0.125)
    assert df.loc["2015-12-17", "target"] == pytest.approx(0.375)
    assert df.loc["2010-06-01", "target_upper"] == 0.25
    assert (
        df.loc[:"2008-12-15", "target_upper"] == df.loc[:"2008-12-15", "target"]
    ).all()


def test_build_target_series_rejects_overlap(pieces):
    point, upper, lower = pieces
    point = pd.concat([point, _series([("2008-12-16", 0.25)], "DFEDTAR")])
    with pytest.raises(ValueError, match="overlap"):
        pt.build_target_series(point, upper, lower)


def test_build_target_series_rejects_inverted_range(pieces):
    point, upper, lower = pieces
    with pytest.raises(ValueError, match="below lower"):
        pt.build_target_series(point, lower, upper)


def test_build_target_series_rejects_empty_range_data(pieces):
    point = pieces[0]
    empty = pd.Series([], index=pd.DatetimeIndex([]), dtype=float)
    with pytest.raises(ValueError, match="DFEDTARU has no observations"):
        pt.build_target_series(point, empty, empty)


def test_build_target_series_rejects_a_gap_between_regimes(pieces):
    point, upper, lower = pieces
    later_upper = upper.set_axis(upper.index + pd.Timedelta(days=30))
    later_lower = lower.set_axis(lower.index + pd.Timedelta(days=30))
    with pytest.raises(ValueError, match="carried across the gap"):
        pt.build_target_series(point, later_upper, later_lower)


def test_target_change_events(pieces):
    df = pt.build_target_series(*pieces)
    ev = pt.target_change_events(df["target"])
    assert ev["effective_date"].tolist() == list(
        pd.to_datetime(["2008-12-16", "2015-12-17"])
    )
    assert ev["change_bps"].tolist() == [-87.5, 25.0]


def _daily(pairs, start, end):
    """Calendar-day step series from (effective_date, level) pairs."""
    idx = pd.date_range(start, end, freq="D")
    s = pd.Series(np.nan, index=idx)
    for d, v in pairs:
        s.loc[d:] = v
    return s


def test_align_moves_next_day_change_to_announcement():
    # Liftoff: announced 2015-12-16, effective 2015-12-17
    s = _daily(
        [("2015-12-01", 0.125), ("2015-12-17", 0.375)], "2015-12-01", "2015-12-31"
    )
    aligned, ev = pt.align_changes_to_announcements(s, ["2015-10-28", "2015-12-16"])
    assert aligned.loc["2015-12-15"] == 0.125
    assert aligned.loc["2015-12-16"] == 0.375
    row = ev.iloc[0]
    assert row["matched"] and row["lag_days"] == 1
    assert row["announcement_date"] == pd.Timestamp("2015-12-16")


def test_align_leaves_same_day_change_alone():
    s = _daily([("2001-01-01", 6.5), ("2001-01-03", 6.0)], "2001-01-01", "2001-01-10")
    aligned, ev = pt.align_changes_to_announcements(s, ["2001-01-03"])
    pd.testing.assert_series_equal(aligned, s)
    assert ev.iloc[0]["lag_days"] == 0


def test_align_handles_weekend_announcement():
    # Sunday 2020-03-15 announcement, effective Monday 2020-03-16
    s = _daily(
        [("2020-03-01", 1.125), ("2020-03-16", 0.125)], "2020-03-01", "2020-03-20"
    )
    aligned, _ = pt.align_changes_to_announcements(s, ["2020-03-15"])
    assert aligned.loc["2020-03-15"] == 0.125
    assert aligned.loc["2020-03-14"] == 1.125


def test_align_flags_unmatched_and_pre_1994_changes():
    s = _daily(
        [("1990-01-01", 8.25), ("1990-02-08", 8.0), ("1998-01-20", 7.75)],
        "1990-01-01",
        "1998-02-01",
    )
    # A 1990 meeting the day before the change, and no announcement near 1998-01-20
    aligned, ev = pt.align_changes_to_announcements(s, ["1990-02-07", "1997-12-16"])
    assert not ev["matched"].any()
    assert aligned.loc["1990-02-07"] == 8.25  # not re-dated: before start_date
    # With the guard off, the 1990 change is re-dated
    aligned_all, ev_all = pt.align_changes_to_announcements(
        s, ["1990-02-07", "1997-12-16"], start_date=None
    )
    assert aligned_all.loc["1990-02-07"] == 8.0
    assert ev_all["matched"].tolist() == [True, False]


def test_align_respects_max_lag():
    s = _daily(
        [("2016-01-01", 0.375), ("2016-01-08", 0.625)], "2016-01-01", "2016-01-15"
    )
    _, ev = pt.align_changes_to_announcements(s, ["2016-01-04"], max_lag_days=3)
    assert not ev["matched"].iloc[0]


def test_check_known_changes():
    s = _daily(
        [("2015-12-01", 0.125), ("2015-12-16", 0.375)], "2015-12-01", "2015-12-31"
    )
    out = pt.check_known_changes(s)
    liftoff = out.set_index("announcement_date").loc["2015-12-16"]
    assert liftoff["ok"] == 1
    outside = out.set_index("announcement_date").loc["2001-01-03"]
    assert np.isnan(outside["ok"])


def test_scheduled_meeting_takes_priority_over_a_later_call():
    # Liftoff takes effect the day after the meeting; a call dated in between
    # must not take the change away from the meeting.
    s = _daily([("2015-12-01", 0.125), ("2015-12-17", 0.375)], "2015-12-01", "2015-12-31")
    aligned, ev = pt.align_changes_to_announcements(
        s, ["2015-12-16", "2015-12-17"], priority_dates=["2015-12-16"]
    )
    assert ev.iloc[0]["announcement_date"] == pd.Timestamp("2015-12-16")
    assert aligned.loc["2015-12-16"] == 0.375
    _, ev_no_priority = pt.align_changes_to_announcements(s, ["2015-12-16", "2015-12-17"])
    assert ev_no_priority.iloc[0]["announcement_date"] == pd.Timestamp("2015-12-17")


PULLED_AT = "2009-01-01"  # the fake FRED data end in December 2008
FRED_BODIES = {
    "DFEDTAR": "observation_date,DFEDTAR\n2008-12-12,1.00\n2008-12-15,1.00\n",
    "DFEDTARU": "observation_date,DFEDTARU\n2008-12-16,0.25\n",
    "DFEDTARL": "observation_date,DFEDTARL\n2008-12-16,0.00\n",
}


class _Response:
    def __init__(self, text):
        self.text, self.content = text, text.encode()

    def raise_for_status(self):
        pass


class _Session:
    """Stands in for the retrying FRED session; can fail on one series."""

    def __init__(self, bodies, fail_on=None):
        self.bodies, self.fail_on = bodies, fail_on

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def get(self, url, timeout):
        series = url.split("id=")[1]
        if series == self.fail_on:
            raise pt.requests.ConnectionError("FRED unavailable")
        return _Response(self.bodies[series])


def _published(directory):
    return {p.name: p.read_bytes() for p in directory.iterdir() if not p.name.startswith(".")}


def test_pull_publishes_raw_files_and_the_target_with_its_manifest(tmp_path, monkeypatch):
    monkeypatch.setattr(pt, "fred_session", lambda: _Session(FRED_BODIES))
    target = pt.pull_fed_funds_target(tmp_path, now=PULLED_AT)
    raw, clean = tmp_path / "raw" / "fred", tmp_path / "clean"
    assert sorted(_published(raw)) == sorted(pt.raw_file_names())
    assert sorted(_published(clean)) == sorted(pt.clean_file_names())
    for series in pt.TARGET_SERIES_IDS:
        assert (raw / f"{series}.csv").read_text() == FRED_BODIES[series]
    manifest = json.loads((clean / pt.MANIFEST_NAME).read_text())
    assert set(manifest["series"]) == set(pt.TARGET_SERIES_IDS)
    assert manifest["series"]["DFEDTARU"]["last_observation"] == "2008-12-16"
    assert manifest["series"]["DFEDTAR"]["sha256"] == hashlib.sha256(
        FRED_BODIES["DFEDTAR"].encode()
    ).hexdigest()
    assert manifest["pulled_at_utc"].endswith("+00:00")
    loaded = pt.load_fed_funds_target(tmp_path)
    assert manifest["target_last_date"] == f"{loaded.index.max():%Y-%m-%d}"
    assert manifest["target_rows"] == len(loaded) == len(target)
    assert loaded.loc["2008-12-16", "target"] == pytest.approx(0.125)
    assert loaded.loc["2008-12-16", "target_upper"] == 0.25


def test_failed_download_leaves_the_previous_pull_untouched(tmp_path, monkeypatch):
    monkeypatch.setattr(pt, "fred_session", lambda: _Session(FRED_BODIES))
    pt.pull_fed_funds_target(tmp_path, now=PULLED_AT)
    raw, clean = tmp_path / "raw" / "fred", tmp_path / "clean"
    raw_before, clean_before = _published(raw), _published(clean)

    newer = dict(FRED_BODIES, DFEDTAR="observation_date,DFEDTAR\n2008-12-11,1.00\n")
    monkeypatch.setattr(pt, "fred_session", lambda: _Session(newer, fail_on="DFEDTARL"))
    with pytest.raises(pt.requests.ConnectionError):
        pt.pull_fed_funds_target(tmp_path, now=PULLED_AT)
    # The first series downloaded fine, but nothing was published.
    assert _published(raw) == raw_before
    assert _published(clean) == clean_before


def test_failed_target_publication_keeps_target_and_manifest_together(tmp_path, monkeypatch):
    monkeypatch.setattr(pt, "fred_session", lambda: _Session(FRED_BODIES))
    pt.pull_fed_funds_target(tmp_path, now=PULLED_AT)
    clean = tmp_path / "clean"
    clean_before = _published(clean)

    newer = dict(FRED_BODIES, DFEDTARU="observation_date,DFEDTARU\n2008-12-16,0.25\n2008-12-17,0.25\n")
    newer["DFEDTARL"] = "observation_date,DFEDTARL\n2008-12-16,0.00\n2008-12-17,0.00\n"
    monkeypatch.setattr(pt, "fred_session", lambda: _Session(newer))
    publish = pt.publish_staged_files

    def fail_on_clean(staging, directory, names):
        if Path(directory) == clean:
            raise OSError("disk full while publishing the target")
        return publish(staging, directory, names)

    monkeypatch.setattr(pt, "publish_staged_files", fail_on_clean)
    with pytest.raises(OSError, match="disk full"):
        pt.pull_fed_funds_target(tmp_path, now=PULLED_AT)
    # The target and the manifest describing it are still the previous pair.
    assert _published(clean) == clean_before
    manifest = json.loads((clean / pt.MANIFEST_NAME).read_text())
    assert manifest["target_last_date"] == f"{pt.load_fed_funds_target(tmp_path).index.max():%Y-%m-%d}"
    # The newer raw archive no longer matches the manifest, which flags the gap.
    raw_now = (tmp_path / "raw" / "fred" / "DFEDTARU.csv").read_bytes()
    assert hashlib.sha256(raw_now).hexdigest() != manifest["series"]["DFEDTARU"]["sha256"]


def test_fred_session_retries_transient_failures():
    with pt.fred_session() as session:
        retry = session.get_adapter("https://fred.stlouisfed.org").max_retries
    assert retry.total == 3 and retry.backoff_factor == 1
    assert {429, 500, 502, 503, 504} <= set(retry.status_forcelist)


def test_stale_pull_is_rejected_and_nothing_is_written(tmp_path, monkeypatch):
    monkeypatch.setattr(pt, "fred_session", lambda: _Session(FRED_BODIES))
    with pytest.raises(ValueError, match="more than 31 days before the pull"):
        pt.pull_fed_funds_target(tmp_path, now="2026-12-06")
    assert not (tmp_path / "raw").exists() and not (tmp_path / "clean").exists()
