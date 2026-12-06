"""Pull and build the federal funds target rate used in Part D.

FRED publishes the target in two pieces:

- ``DFEDTAR``: the single target rate, through 2008-12-15.
- ``DFEDTARU`` / ``DFEDTARL``: upper and lower limits of the target range,
  from 2008-12-16 onward.

``build_target_series`` stitches them into one calendar-day series. During the
range period the ``target`` column is the midpoint of the range, so a 25 bp
move in the range is a 25 bp move in ``target``.

FRED dates a change by the day it took *effect*. Since the range regime began,
changes have generally taken effect the day after the FOMC announcement, so a
window that ends on an announcement day would miss that day's decision.
``align_changes_to_announcements`` moves each change back to its announcement
date when an announcement falls within a few days before it. Run it with the
full announcement list (scheduled and unscheduled) from Part A's calendar.
"""

import hashlib
import io
import json
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from atomic_io import publish_staged_files
from settings import config

FRED_CSV_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
TARGET_SERIES_IDS = ("DFEDTAR", "DFEDTARU", "DFEDTARL")
TARGET_NAME = "fed_funds_target"
MANIFEST_NAME = f"{TARGET_NAME}_manifest.json"
# Bounded retries with backoff, as in Part A's source downloader, also covering
# transient server responses.
RETRY = {"total": 3, "backoff_factor": 1, "status_forcelist": (429, 500, 502, 503, 504)}
# FRED updates the target range daily; a pull whose latest observation is much
# older than the pull itself means the download is incomplete.
MAX_STALENESS_DAYS = 31


def raw_file_names():
    """Raw FRED files published together to ``<DATA_DIR>/raw/fred/``."""
    return [f"{series}.csv" for series in TARGET_SERIES_IDS]


def clean_file_names():
    """The target and its manifest, published together to ``<DATA_DIR>/clean/``."""
    return [f"{TARGET_NAME}.csv", f"{TARGET_NAME}.parquet", MANIFEST_NAME]

# Well-known announcements, used to sanity-check the pulled series after
# alignment. Levels are the (midpoint) target in percent after the decision.
KNOWN_TARGET_CHANGES = pd.DataFrame(
    [
        ("1994-02-04", 3.25, "First publicly announced change"),
        ("2001-01-03", 6.00, "Intermeeting cut"),
        ("2001-09-17", 3.00, "Intermeeting cut after 9/11"),
        ("2008-01-22", 3.50, "Intermeeting cut"),
        ("2008-12-16", 0.125, "Move to 0-0.25 range"),
        ("2015-12-16", 0.375, "Liftoff to 0.25-0.50"),
        ("2020-03-03", 1.125, "Intermeeting cut to 1.00-1.25"),
        ("2020-03-15", 0.125, "Sunday intermeeting cut to 0-0.25"),
    ],
    columns=["announcement_date", "target_after", "note"],
).assign(announcement_date=lambda d: pd.to_datetime(d["announcement_date"]))


def parse_fred_csv(text, series_id):
    """Parse a fredgraph CSV into a float Series indexed by date.

    FRED has used both ``DATE`` and ``observation_date`` as the first column
    name, so the date column is taken by position. FRED marks a missing value
    with "."; those (and blank cells) are dropped. Any other non-numeric value
    raises, because dropping it would let the previous rate be carried forward
    over a real change.
    """
    df = pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False)
    if series_id not in df.columns:
        raise ValueError(
            f"Column {series_id!r} not found in FRED CSV: {list(df.columns)}"
        )
    raw = df[series_id].str.strip()
    missing = raw.isin([".", ""])
    values = pd.to_numeric(raw.where(~missing), errors="coerce")
    bad = values.isna() & ~missing
    if bad.any():
        first = bad.to_numpy().nonzero()[0][0]
        raise ValueError(
            f"{int(bad.sum())} non-numeric {series_id} values in the FRED CSV, "
            f"e.g. {raw.iloc[first]!r} on {df.iloc[first, 0]}"
        )
    index = pd.DatetimeIndex(pd.to_datetime(df[df.columns[0]]), name="date")
    return pd.Series(values.to_numpy(), index=index, name=series_id).dropna().sort_index()


def fred_session():
    """HTTP session that retries transient FRED failures with backoff."""
    session = requests.Session()
    session.mount("https://", HTTPAdapter(max_retries=Retry(**RETRY)))
    return session


def fetch_fred_csv(session, series_id, timeout=30):
    """Download one FRED series as raw CSV bytes (no API key needed)."""
    response = session.get(FRED_CSV_URL.format(series_id=series_id), timeout=timeout)
    response.raise_for_status()
    return response.content


def build_target_series(point, upper, lower):
    """Stitch the point target and the target range into one daily DataFrame.

    Parameters
    ----------
    point, upper, lower : pd.Series
        ``DFEDTAR``, ``DFEDTARU`` and ``DFEDTARL``, in percent, indexed by date.

    Returns
    -------
    pd.DataFrame
        Indexed by every calendar day from the first to the last observation,
        with columns ``target`` (point, or range midpoint), ``target_upper``,
        ``target_lower`` and ``regime`` ("point" or "range"). Gaps are filled
        forward, since the target stays in force until it is changed.
    """
    for name, values in (("DFEDTAR", point), ("DFEDTARU", upper), ("DFEDTARL", lower)):
        if len(values) == 0:
            raise ValueError(f"{name} has no observations; refusing to build the target.")
    if upper.index.min() - point.index.max() > pd.Timedelta(days=1):
        raise ValueError(
            f"The point target ends {point.index.max():%Y-%m-%d} but the range starts "
            f"{upper.index.min():%Y-%m-%d}; the target would be carried across the gap."
        )
    rng = pd.concat({"target_upper": upper, "target_lower": lower}, axis=1)
    if rng.isna().any().any():
        raise ValueError(
            "Upper and lower range limits must be observed on the same dates."
        )
    if (rng["target_upper"] < rng["target_lower"]).any():
        raise ValueError("Upper limit below lower limit in target range data.")
    overlap = point.index.intersection(rng.index)
    if len(overlap) > 0:
        raise ValueError(
            f"Point target and target range overlap on {len(overlap)} dates."
        )

    point_df = pd.DataFrame(
        {
            "target": point,
            "target_upper": point,
            "target_lower": point,
            "regime": "point",
        }
    )
    range_df = rng.assign(
        target=(rng["target_upper"] + rng["target_lower"]) / 2, regime="range"
    )[["target", "target_upper", "target_lower", "regime"]]

    out = pd.concat([point_df, range_df]).sort_index()
    full_index = pd.date_range(out.index.min(), out.index.max(), freq="D", name="date")
    return out.reindex(full_index).ffill()


def target_change_events(target):
    """Return the dates on which ``target`` changed, with the change in bps."""
    diff = target.diff()
    changed = diff.fillna(0).ne(0)
    return pd.DataFrame(
        {
            "effective_date": target.index[changed],
            "target_before": target.shift(1)[changed].to_numpy(),
            "target_after": target[changed].to_numpy(),
            "change_bps": (diff[changed] * 100).round(4).to_numpy(),
        }
    )


def align_changes_to_announcements(
    target, announcement_dates, max_lag_days=3, start_date="1994-01-01", priority_dates=None
):
    """Re-date target changes from their effective date to their announcement date.

    For each change effective on day ``d``, the latest announcement ``a`` with
    ``0 <= d - a <= max_lag_days`` (calendar days) is treated as the day the
    change became known, and the new level is applied from ``a`` onward.
    Changes with no announcement in that window are left where they are and
    flagged in the returned event table (``matched == False``); before 1994
    most changes were not announced, so expect many unmatched events there.

    Parameters
    ----------
    target : pd.Series
        Calendar-day target level (e.g. ``build_target_series(...)["target"]``).
    announcement_dates : iterable of dates
        All FOMC announcement dates: scheduled meetings, unscheduled meetings
        and conference calls.
    max_lag_days : int
        Largest gap allowed between announcement and effective date. Three
        days covers a Friday announcement that takes effect on Monday.
    start_date : date-like or None
        Only changes effective on or after this date are re-dated. Before
        1994 the FOMC did not announce its decisions and changes were often
        implemented days after a meeting, so attributing them to the meeting
        date would be wrong. Set to None to align every change.
    priority_dates : iterable of dates, optional
        Searched first (pass the scheduled meetings), so a change that takes
        effect the day after a scheduled meeting is attributed to that meeting
        even if a conference call is dated in between. ``announcement_dates``
        are searched only when no priority date is in range.

    Returns
    -------
    aligned : pd.Series
        Target level dated by announcement.
    events : pd.DataFrame
        One row per change with ``effective_date``, ``announcement_date``,
        ``lag_days`` and ``matched``.
    """
    if not target.index.is_monotonic_increasing:
        raise ValueError("target index must be sorted.")

    def as_index(dates):
        return pd.DatetimeIndex(pd.to_datetime(list(dates))).unique().sort_values()

    def latest_within(dates, d):
        pos = dates.searchsorted(d, side="right") - 1
        if pos >= 0 and 0 <= (d - dates[pos]).days <= max_lag_days:
            return dates[pos]
        return pd.NaT

    announcements = as_index(announcement_dates)
    priority = as_index(priority_dates if priority_dates is not None else [])
    start = pd.Timestamp(start_date) if start_date is not None else None
    events = target_change_events(target)
    aligned = target.copy()

    announcement_col, lag_col = [], []
    for _, row in events.iterrows():
        d = row["effective_date"]
        a = pd.NaT
        if start is None or d >= start:
            a = latest_within(priority, d)
            if pd.isna(a):
                a = latest_within(announcements, d)
        if pd.notna(a):
            if (d - a).days > 0:
                aligned.loc[a : d - pd.Timedelta(days=1)] = row["target_after"]
            announcement_col.append(a)
            lag_col.append((d - a).days)
        else:
            announcement_col.append(pd.NaT)
            lag_col.append(np.nan)

    events = events.assign(
        announcement_date=pd.to_datetime(announcement_col),
        lag_days=lag_col,
        matched=pd.Series(pd.to_datetime(announcement_col)).notna().to_numpy(),
    )
    return aligned, events


def check_known_changes(aligned_target, known=KNOWN_TARGET_CHANGES, tol=1e-9):
    """Compare an announcement-dated target with ``KNOWN_TARGET_CHANGES``.

    Returns the known table with the observed level on each announcement date
    and an ``ok`` column. Rows outside the series' date range get ``ok = NaN``.
    """
    observed = aligned_target.reindex(known["announcement_date"]).to_numpy()
    ok = np.where(
        np.isnan(observed), np.nan, np.abs(observed - known["target_after"]) < tol
    )
    return known.assign(observed=observed, ok=ok)


def pull_fed_funds_target(data_dir=None, now=None):
    """Pull the three FRED series and publish the raw files and the stitched target.

    Nothing is written until all three downloads have succeeded and the
    target has been built, so a failed pull leaves everything in place. Then:

    1. the raw CSVs are published together to ``<DATA_DIR>/raw/fred/``;
    2. the target (CSV and Parquet) and its manifest are published together to
       ``<DATA_DIR>/clean/``. The manifest records the pull time, each raw
       file's checksum and observation range, and the target's coverage.

    The pull is rejected, and nothing is written, if the stitched target ends
    more than ``MAX_STALENESS_DAYS`` before ``now`` (default: the current UTC
    time), since that means FRED returned incomplete data.

    The target and the manifest that describes it always change in one step,
    so a failure in step 2 leaves the previous target with its own manifest.
    The raw archives may then be newer; their checksums no longer match the
    manifest, which identifies the interrupted refresh.
    """
    data_dir = Path(data_dir) if data_dir is not None else config("DATA_DIR")
    raw_dir, clean_dir = data_dir / "raw" / "fred", data_dir / "clean"
    with fred_session() as session:
        raw = {series: fetch_fred_csv(session, series) for series in TARGET_SERIES_IDS}
    parsed = [parse_fred_csv(raw[s].decode("utf-8"), s) for s in TARGET_SERIES_IDS]
    target = build_target_series(*parsed)
    now = pd.Timestamp(now) if now is not None else pd.Timestamp(datetime.now(UTC))
    now = now.tz_localize(None) if now.tzinfo is None else now.tz_convert(None)
    if now - target.index.max() > pd.Timedelta(days=MAX_STALENESS_DAYS):
        raise ValueError(
            f"FRED target ends {target.index.max():%Y-%m-%d}, more than "
            f"{MAX_STALENESS_DAYS} days before the pull; not publishing it."
        )
    manifest = {
        "source": FRED_CSV_URL,
        "pulled_at_utc": now.isoformat(timespec="seconds") + "+00:00",
        "target_first_date": f"{target.index.min():%Y-%m-%d}",
        "target_last_date": f"{target.index.max():%Y-%m-%d}",
        "target_rows": len(target),
        "series": {
            series: {
                "first_observation": f"{values.index.min():%Y-%m-%d}",
                "last_observation": f"{values.index.max():%Y-%m-%d}",
                "rows": len(values),
                "sha256": hashlib.sha256(raw[series]).hexdigest(),
            }
            for series, values in zip(TARGET_SERIES_IDS, parsed)
        },
    }

    raw_dir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=raw_dir, prefix=".fred-staging-") as tmp:
        staging = Path(tmp)
        for series, content in raw.items():
            (staging / f"{series}.csv").write_bytes(content)
        publish_staged_files(staging, raw_dir, raw_file_names())

    clean_dir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=clean_dir, prefix=".target-staging-") as tmp:
        staging = Path(tmp)
        frame = target.reset_index()
        # Same file formats as Part A's publish_calendar_frames.
        frame.to_csv(
            staging / f"{TARGET_NAME}.csv",
            index=False,
            date_format="%Y-%m-%d",
            lineterminator="\n",
        )
        frame.to_parquet(staging / f"{TARGET_NAME}.parquet", index=False)
        (staging / MANIFEST_NAME).write_text(json.dumps(manifest, indent=2) + "\n")
        publish_staged_files(staging, clean_dir, clean_file_names())
    return target


def load_fed_funds_target(data_dir=None):
    """Load the published daily target, indexed by date."""
    data_dir = Path(data_dir) if data_dir is not None else config("DATA_DIR")
    frame = pd.read_parquet(data_dir / "clean" / f"{TARGET_NAME}.parquet")
    return frame.set_index("date")


if __name__ == "__main__":
    df = pull_fed_funds_target()
    print(f"Wrote fed funds target, {df.index.min():%Y-%m-%d} to {df.index.max():%Y-%m-%d}.")
