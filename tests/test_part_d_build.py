"""Check the Part D build end to end on synthetic data and Part A's real labels."""

import threading

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal
import pytest
from filelock import FileLock

import build_part_d as bpd
from clean_fomc_calendar import build_cycle_calendar


def _events(first="1992-02-05", last="2020-12-16"):
    """Scheduled meetings about every six weeks, plus one conference call."""
    sched = pd.bdate_range(first, last, freq="30B")
    call = pd.DatetimeIndex([sched[100] + pd.offsets.BDay(12)])
    frame = pd.concat(
        [
            pd.DataFrame({"meeting_end": sched, "event_type": "scheduled_meeting"}),
            pd.DataFrame({"meeting_end": call, "event_type": "conference_call"}),
        ]
    )
    frame["is_scheduled"] = frame["event_type"].eq("scheduled_meeting")
    frame["is_cancelled"] = False
    frame["is_cycle_anchor"] = frame["is_scheduled"]
    return frame.sort_values("meeting_end").reset_index(drop=True)


@pytest.fixture(scope="module")
def world():
    events = _events()
    calendar = build_cycle_calendar(events, start="1994-01-01", end="2019-12-31")
    sessions = (
        mcal.get_calendar("NYSE")
        .valid_days(start_date="1992-01-01", end_date="2019-12-31")
        .tz_localize(None)
    )
    rng = np.random.default_rng(0)
    factors = pd.DataFrame(
        {"market_excess": rng.normal(0.0003, 0.011, len(sessions)), "risk_free": 0.0001},
        index=pd.DatetimeIndex(sessions, name="date"),
    )
    # Target changes take effect the day after some scheduled meetings.
    days = pd.date_range("1990-01-01", "2019-12-31", freq="D")
    target = pd.Series(5.0, index=days)
    level = 5.0
    for d in events.loc[events["is_cycle_anchor"], "meeting_end"]:
        level = float(np.clip(level + rng.choice([-0.25, 0.0, 0.25]), 0.25, 8))
        target.loc[d + pd.Timedelta(days=1) :] = level
    target_daily = pd.DataFrame({"target": target, "target_upper": target})
    return factors, calendar, events, target_daily


def test_build_publishes_every_declared_output(tmp_path, world):
    comparison = bpd.build_outputs(*world, tmp_path, enforce=False)
    published = sorted(p.name for p in tmp_path.iterdir() if not p.name.startswith("."))
    assert published == sorted(bpd.output_names())
    assert {"paper", "this_project", "tolerance", "enforced", "within_tolerance"} <= set(
        comparison.columns
    )
    assert set(bpd.ACCEPTANCE) <= set(comparison.index[comparison["enforced"]])


def test_table9_sample_has_one_row_per_meeting(tmp_path, world):
    bpd.build_outputs(*world, tmp_path, enforce=False)
    data = pd.read_csv(tmp_path / "table9_data_1994_2008.csv", parse_dates=["meeting"])
    events = world[2]
    sched = events.loc[events["is_cycle_anchor"], "meeting_end"]
    expected = sched[(sched >= "1994-01-01") & (sched <= "2008-12-31")]
    assert list(data["meeting"]) == list(expected)
    tidy = pd.read_csv(tmp_path / "table9_1994_2008.csv")
    # Working paper: the first meeting has no change and two lags are needed.
    assert (tidy["nobs"] == len(expected) - 3).all()
    # Published Table IX: the first ones take their changes from late 1993.
    published = pd.read_csv(tmp_path / "table9_1994_2008_published.csv")
    assert (published["nobs"] == len(expected)).all()
    assert {"paper_coef", "paper_tstat"} <= set(tidy.columns)


def test_next_day_target_changes_are_credited_to_the_meeting(tmp_path, world):
    bpd.build_outputs(*world, tmp_path, enforce=False)
    changes = pd.read_csv(tmp_path / "part_d_target_changes.csv", parse_dates=["effective_date"])
    post = changes[changes["effective_date"] >= "1994-01-01"]
    assert post["matched"].all()
    assert set(post["lag_days"]) <= {1.0, 3.0}  # Friday meetings take effect Saturday or Monday


def test_failed_acceptance_publishes_nothing(tmp_path, world):
    # Random synthetic returns cannot match the paper, so acceptance must fail
    with pytest.raises(ValueError, match="outside predeclared tolerance"):
        bpd.build_outputs(*world, tmp_path, enforce=True)
    assert not [p for p in tmp_path.iterdir() if not p.name.startswith(".")]


def test_extended_labels_match_part_a_and_reach_1993(world):
    _, calendar, events, _ = world
    ext = bpd.extended_labels(events, calendar)
    assert ext["date"].min() == pd.Timestamp("1993-01-01")
    overlap = ext[ext["date"] >= calendar["date"].min()].reset_index(drop=True)
    pd.testing.assert_series_equal(overlap["cycle_day"], calendar["cycle_day"], check_names=False)


def test_extended_labels_refuse_a_drifted_calendar(world):
    _, calendar, events, _ = world
    tampered = calendar.copy()
    tampered.loc[100, "cycle_day"] = tampered.loc[100, "cycle_day"] + 1
    with pytest.raises(ValueError, match="differs from Part A"):
        bpd.extended_labels(events, tampered)


def _comparison(**changes):
    values = dict(bpd.PAPER)
    values.update(changes)
    frame = pd.DataFrame({"paper": pd.Series(bpd.PAPER), "this_project": pd.Series(values)})
    frame["difference"] = frame["this_project"] - frame["paper"]
    tol = pd.Series(bpd.ACCEPTANCE, dtype=float)
    frame["enforced"] = frame.index.isin(tol.index)
    frame["tolerance"] = tol.reindex(frame.index).fillna(bpd.REPORTED_COEF_TOLERANCE)
    frame["within_tolerance"] = frame["difference"].abs() <= frame["tolerance"]
    return frame


def test_acceptance_enforces_exact_counts_and_bands():
    bpd.check_acceptance(_comparison())
    with pytest.raises(ValueError, match="n_days"):
        bpd.check_acceptance(_comparison(n_days=5996))
    with pytest.raises(ValueError, match="fig4a_q1_even_bps"):
        bpd.check_acceptance(_comparison(fig4a_q1_even_bps=31.5))


def test_table9_coefficients_are_reported_not_enforced():
    bpd.check_acceptance(_comparison(table9_col3_x=-1.0))


def test_dodo_declares_the_published_outputs():
    import dodo

    targets = dodo.task_part_d()["targets"]
    assert [t.name for t in targets] == bpd.output_names()
    assert "dodo.py" in dodo.task_part_d()["file_dep"]


def _tracking_lock(monkeypatch):
    """Make every new FileLock signal when it starts waiting for the lock."""
    import filelock

    attempting = threading.Event()

    class TrackingLock(filelock.FileLock):
        def acquire(self, *args, **kwargs):
            attempting.set()
            return super().acquire(*args, **kwargs)

    monkeypatch.setattr(filelock, "FileLock", TrackingLock)
    return attempting


def test_inputs_are_read_under_the_publication_lock(tmp_path, world, monkeypatch):
    _, calendar, events, target_daily = world
    clean = tmp_path / "clean"
    clean.mkdir()
    calendar.to_parquet(clean / "fomc_calendar_daily.parquet", index=False)
    events.to_parquet(clean / "fomc_meetings.parquet", index=False)
    target_daily.rename_axis("date").reset_index().to_parquet(
        clean / "fed_funds_target.parquet", index=False
    )
    publisher = FileLock(str(clean / ".publish.lock"))
    publisher.acquire()  # a calendar refresh is mid-publication
    attempting = _tracking_lock(monkeypatch)
    done, result = threading.Event(), {}

    def read():
        result["inputs"] = bpd.read_inputs(tmp_path)
        done.set()

    reader = threading.Thread(target=read)
    reader.start()
    try:
        # Handshake: only check for blocking once the reader is waiting on the lock.
        assert attempting.wait(10), "reader never tried to take the lock"
        assert not done.wait(0.3), "inputs were read while a publication held the lock"
    finally:
        publisher.release()
    assert done.wait(10)
    reader.join()
    cal, ev, tgt = result["inputs"]
    assert len(cal) == len(calendar) and len(ev) == len(events)
    assert tgt.index.name == "date" and "target_upper" in tgt


def test_cleaning_the_target_waits_for_the_publication_lock(tmp_path, monkeypatch):
    import dodo

    clean = tmp_path / "clean"
    files = [clean / "fed_funds_target.parquet", tmp_path / "raw" / "fred" / "DFEDTAR.csv"]
    for f in files:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("x")
    monkeypatch.setattr(dodo, "CLEAN", clean)
    monkeypatch.setattr(dodo, "PART_D_TARGET_FILES", files)
    assert dodo.task_part_d_target()["clean"] == [dodo.clean_part_d_target]

    publisher = FileLock(str(clean / ".publish.lock"))
    publisher.acquire()
    attempting = _tracking_lock(monkeypatch)
    cleaner = threading.Thread(target=dodo.clean_part_d_target)
    cleaner.start()
    try:
        assert attempting.wait(10)
        cleaner.join(0.3)
        assert all(f.exists() for f in files), "files removed while the lock was held"
    finally:
        publisher.release()
    cleaner.join(10)
    assert not any(f.exists() for f in files)


def test_target_refresh_propagates_to_the_part_d_build():
    import dodo
    import pull_fed_funds_target as pt

    target_task = dodo.task_part_d_target()
    assert [p.name for p in target_task["targets"]] == pt.raw_file_names() + pt.clean_file_names()
    # `doit forget part_d_target` re-pulls; a changed target then rebuilds Part D.
    assert dodo.CLEAN / "fed_funds_target.parquet" in dodo.task_part_d()["file_dep"]
    assert "part_d_target" in dodo.task_part_d()["task_dep"]


def test_an_old_target_cache_keeps_later_meetings_out_of_table9(tmp_path, world):
    factors, calendar, events, target_daily = world
    old_cache = target_daily.loc[:"2012-06-30"]
    bpd.build_outputs(factors, calendar, events, old_cache, tmp_path, enforce=False)
    data = pd.read_csv(tmp_path / "table9_data_1994_latest.csv", parse_dates=["meeting"])
    late = data["meeting"] + pd.Timedelta(days=3) > pd.Timestamp("2012-06-30")
    assert late.any() and data.loc[late, "y"].isna().all()  # never a zero change
    assert data.loc[~late, "target_after"].notna().all()
    windows = pd.read_csv(tmp_path / "part_d_sample_windows.csv").set_index(["output", "sample"])
    row = windows.loc[("table9", "1994_latest")]
    assert row["target_observed_through"] == "2012-06-30"
    assert row["meetings_with_target"] == (~late).sum()


def test_html_pages_for_the_chartbook_site(tmp_path, world):
    bpd.build_outputs(*world, tmp_path, enforce=False)
    fig = (tmp_path / "figure4a_1994_2016.html").read_text()
    assert "data:image/png;base64," in fig
    assert "lowest-quintile weeks" in fig and "Replication of the published figure" in fig
    oos = (tmp_path / "figure4a_2017_latest.html").read_text()
    assert "1994-2016 quintile cutoffs held fixed" in oos
    table = (tmp_path / "table9_1994_2008.html").read_text()
    assert table.count("<th>") == 4  # label column + three decline definitions
    assert "N (FOMC meetings)" in table and "Newey-West with 8 lags" in table
    published = (tmp_path / "table9_1994_2008_published.html").read_text()
    assert "all 120 scheduled meetings" in published


def test_chartbook_registers_part_d_outputs():
    import tomllib

    import dodo
    from settings import config

    root = config("BASE_DIR")
    manifest = tomllib.loads((root / "chartbook.toml").read_text())
    published = set(bpd.output_names())
    charts = {k: v for k, v in manifest["charts"].items() if "Part D" in v["tags"]}
    frames = {k: v for k, v in manifest["dataframes"].items() if "Part D" in v["tags"]}
    assert {"figure4a_1994_2016", "figure4b_1994_2016", "table9_1994_2008"} <= set(charts)
    for entry in [*charts.values(), *frames.values()]:
        path = entry["path"]
        if path.startswith("_output/part_d/"):
            assert path.rsplit("/", 1)[1] in published, path
    for chart in charts.values():
        assert chart["dataframe"] in manifest["dataframes"]
        assert chart["path"].endswith(".html")
    site = dodo.task_build_chartbook_site()
    assert "part_d" in site["task_dep"]
    site_deps = {str(p) for p in site["file_dep"]}
    for chart in charts.values():
        assert str(dodo.OUTPUT / "part_d" / chart["path"].rsplit("/", 1)[1]) in site_deps
    assert (root / "docs_src/site/project_overview/part_d.md").exists()
    assert "project_overview/part_d" in (root / "docs_src/site/project_overview.md").read_text()


def test_zero_lower_bound_is_read_from_the_target():
    days = pd.bdate_range("2008-12-01", "2009-01-30", name="date")
    upper = pd.Series(1.0, index=pd.date_range("2008-01-01", "2009-01-20", freq="D"))
    upper.loc["2008-12-16":] = 0.25  # into the 0-0.25% range on the announcement day
    masks = bpd.regime_masks(days, upper)
    zlb = masks["zlb"]
    assert not zlb.loc[:"2008-12-15"].any()
    assert zlb.loc["2008-12-16":"2009-01-20"].all()
    # After the last target observation nothing is classified as ZLB.
    assert not zlb.loc["2009-01-21":].any()
    assert bpd.mask_periods(zlb) == "2008-12-16 to 2009-01-20"


def test_regime_dates_match_the_documented_events():
    days = pd.bdate_range("2011-04-25", "2023-07-28")
    masks = bpd.regime_masks(days, pd.Series(dtype=float))
    assert masks["press_conference"].loc["2011-04-26":"2011-04-27"].tolist() == [False, True]
    hiking = masks["hiking_2022_2023"]
    assert bpd.mask_periods(hiking) == "2022-03-16 to 2023-07-26"


def test_mask_periods_lists_each_run():
    idx = pd.bdate_range("2020-01-01", periods=8)
    mask = pd.Series([False, True, True, False, False, True, False, True], index=idx)
    assert bpd.mask_periods(mask) == "2020-01-02 to 2020-01-03; 2020-01-08 to 2020-01-08; 2020-01-10 to 2020-01-10"


def test_regime_summary_explains_where_table9_is_estimated(tmp_path, world):
    factors, calendar, events, target_daily = world
    at_zlb = target_daily.clip(lower=0.5)  # keep the random walk off the ZLB...
    at_zlb.loc["2009-01-01":"2011-12-31", "target_upper"] = 0.25  # ...except here, with no moves
    bpd.build_outputs(factors, calendar, events, at_zlb, tmp_path, enforce=False)
    summary = pd.read_csv(tmp_path / "part_d_regimes.csv").set_index("regime")
    assert list(summary.index) == ["zlb", "press_conference", "hiking_2022_2023"]
    # The move takes effect 2009-01-01; re-dated to a meeting up to 3 days earlier.
    start, end = summary.loc["zlb", "periods"].split(" to ")
    assert pd.Timestamp("2008-12-29") <= pd.Timestamp(start) <= pd.Timestamp("2009-01-01")
    assert end == "2011-12-30"
    assert not summary.loc["zlb", "table9_estimated"]
    assert "moved at only" in summary.loc["zlb", "table9_note"]
    assert summary.loc["press_conference", "table9_estimated"]
    tidy = pd.read_csv(tmp_path / "table9_press_conference.csv")
    assert set(tidy["column"]) == {1, 2, 3}
    # The synthetic data end in 2019, so the hiking cycle has no meetings.
    assert summary.loc["hiking_2022_2023", "meetings"] == 0
    assert not summary.loc["hiking_2022_2023", "table9_estimated"]
    figure = pd.read_csv(tmp_path / "figure4a_regimes.csv")
    assert {"1994_2016", "zlb", "press_conference"} <= set(figure["regime"])


def test_report_section_uses_only_generated_macros_and_files(tmp_path, world):
    import re

    import dodo
    from settings import config

    bpd.build_outputs(*world, tmp_path, enforce=False)
    reports = config("BASE_DIR") / "reports"
    section = (reports / "part_d_section.tex").read_text() + (reports / "part_d_appendix.tex").read_text()
    assert "part_d_appendix.tex" in (reports / "part_a_report.tex").read_text()
    defined = set(re.findall(r"\\newcommand\{\\(PartD\w+)\}", (tmp_path / "part_d_summary.tex").read_text()))
    used = set(re.findall(r"\\(PartD\w+)", section))
    assert used and used <= defined, sorted(used - defined)
    flags = re.findall(r"\\newcommand\{\\(PartD\w+(?:HeldUp|Significant|Estimated|Reversed|Smaller|Within|Monotone))\}\{(.*?)\}",
                       (tmp_path / "part_d_summary.tex").read_text())
    assert flags and all(value in ("0", "1") for _, value in flags)
    included = set(re.findall(r"(?:includegraphics(?:\[[^]]*\])?|input)\{([^}]+)\}", section))
    report_files = {p.name for p in dodo.part_d_report_files()}
    assert "figure4b_2017_latest.pdf" in included
    assert included <= report_files <= set(bpd.output_names())


def test_press_conference_table9_keeps_its_first_meetings(tmp_path, world):
    bpd.build_outputs(*world, tmp_path, enforce=False)
    data = pd.read_csv(tmp_path / "table9_data_press_conference.csv", parse_dates=["meeting"])
    assert bpd.REGIME_TABLE9_HISTORY is True
    assert data["meeting"].min() >= pd.Timestamp(bpd.PRESS_CONFERENCE_START)
    # The first meetings of the era have a change and both lags from earlier meetings...
    assert data.loc[:2, ["y", "y_lag1", "y_lag2"]].notna().all().all()
    # ...so every meeting with an observed target and a return sum is used.
    tidy = pd.read_csv(tmp_path / "table9_press_conference.csv")
    usable = data[["y", "y_lag1", "y_lag2", "x1"]].dropna()
    assert (tidy.loc[tidy["column"] == 1, "nobs"] == len(usable)).all()
