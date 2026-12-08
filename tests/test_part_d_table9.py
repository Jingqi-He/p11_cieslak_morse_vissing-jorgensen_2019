"""Check Table 9: meeting-to-meeting target changes, look-back sums and estimation."""

import numpy as np
import pandas as pd
import pytest

import reversals as rv
import table9 as t9


def _target(pairs, start="1993-01-01", end="1995-12-31"):
    """Calendar-day step series from (announcement_date, level) pairs."""
    s = pd.Series(np.nan, index=pd.date_range(start, end, freq="D"))
    for d, v in pairs:
        s.loc[d:] = v
    return s


# ---- Window 1: target change from meeting m-1 to meeting m ----------------


def test_meeting_changes_include_intermeeting_moves():
    t = _target(
        [
            ("1993-01-01", 3.0),
            ("1994-02-04", 3.25),
            ("1994-04-18", 3.75),
            ("1994-05-17", 4.25),
        ]
    )
    f = t9.meeting_target_changes(
        t, ["1994-02-04", "1994-03-22", "1994-05-17", "1994-07-06"]
    )
    assert np.isnan(f["y"].iloc[0])  # first meeting in the sample has no y
    # Mar->May includes the April 18 intermeeting hike: 3.25 -> 4.25
    assert f["y"].iloc[1:].tolist() == [0.0, 1.0, 0.0]
    assert f.loc["1994-07-06", "y_lag1"] == 1.0
    assert f.loc["1994-07-06", "y_lag2"] == 0.0


def test_meeting_day_decision_counts_for_that_meeting():
    t = _target([("1993-01-01", 3.0), ("1994-02-04", 3.25)])
    f = t9.meeting_target_changes(t, ["1993-12-21", "1994-02-04"])
    assert f.loc["1994-02-04", "target_after"] == 3.25
    assert f.loc["1994-02-04", "y"] == pytest.approx(0.25)


def test_meeting_changes_sort_and_dedupe_dates():
    t = _target([("1993-01-01", 3.0)])
    f = t9.meeting_target_changes(t, ["1994-03-22", "1994-02-04", "1994-02-04"])
    assert list(f.index) == list(pd.to_datetime(["1994-02-04", "1994-03-22"]))


def test_meetings_beyond_the_target_data_are_missing_not_zero():
    # Target cache ends 2008-02-01: the March meeting's outcome is unknown
    t = _target([("2007-01-01", 3.0), ("2008-01-22", 3.5)], start="2007-01-01", end="2008-02-01")
    f = t9.meeting_target_changes(t, ["2007-12-11", "2008-01-25", "2008-03-01", "2008-04-30"])
    assert f.loc["2008-01-25", "y"] == pytest.approx(0.5)  # observed 7 days past the meeting
    assert f.loc["2008-03-01":, "target_after"].isna().all()
    assert f.loc["2008-03-01":, "y"].isna().all()  # not 0.0
    assert np.isnan(f.loc["2008-04-30", "y_lag1"])


def test_meeting_needs_the_settle_window_observed():
    # A decision announced Friday 2008-01-25 could take effect Monday the 28th
    t = _target([("2007-01-01", 3.0)], start="2007-01-01", end="2008-01-27")
    f = t9.meeting_target_changes(t, ["2007-12-11", "2008-01-25"])
    assert np.isnan(f.loc["2008-01-25", "target_after"])
    t_longer = _target([("2007-01-01", 3.0)], start="2007-01-01", end="2008-01-28")
    f_longer = t9.meeting_target_changes(t_longer, ["2007-12-11", "2008-01-25"])
    assert f_longer.loc["2008-01-25", "y"] == 0.0


def test_regression_drops_meetings_without_an_observed_target():
    idx = pd.bdate_range("1993-01-01", "1996-12-31", name="date")
    panel = pd.DataFrame({"xret": 0.001, "week_group": "even"}, index=idx)
    for k in (1, 2, 3):
        panel[f"decline_{k}"] = idx.day % (k + 2) == 0
    meetings = pd.bdate_range("1994-01-03", "1996-12-31", freq="30B")
    rng = np.random.default_rng(3)
    full = pd.Series(3.0, index=pd.date_range("1993-01-01", "1996-12-31", freq="D"))
    for m in meetings:
        full.loc[m:] = full.loc[m - pd.Timedelta(days=1)] + rng.choice([-0.25, 0.25])
    cut = full.loc[:"1995-12-31"]
    n_full = t9.run_table9(t9.build_table9_frame(panel, full, meetings, "1994-01-01"))[0]["nobs"]
    n_cut = t9.run_table9(t9.build_table9_frame(panel, cut, meetings, "1994-01-01"))[0]["nobs"]
    assert n_cut < n_full
    assert n_cut == ((meetings + pd.Timedelta(days=3)) <= pd.Timestamp("1995-12-31")).sum() - 3


# ---- Window 2: the year before meeting m ------------------------------------


def test_past_year_sum_bounds():
    daily = pd.Series(0.0, index=pd.bdate_range("1993-01-01", "1995-01-31"))
    daily.loc["1994-03-22"] = 1.0  # meeting day: excluded by default
    daily.loc["1994-03-21"] = 0.1  # day before: included
    daily.loc["1993-03-22"] = 5.0  # exactly one year earlier: excluded
    daily.loc["1993-03-23"] = 0.01  # first day inside the window
    assert t9.past_year_sums(daily, ["1994-03-22"])[0] == pytest.approx(0.11)
    assert t9.past_year_sums(daily, ["1994-03-22"], include_meeting_day=True)[
        0
    ] == pytest.approx(1.11)


def test_past_year_sum_nan_without_full_year_of_data():
    daily = pd.Series(1.0, index=pd.bdate_range("1994-01-03", "1994-12-30"))
    out = t9.past_year_sums(daily, ["1994-06-01", "1995-01-04"])
    assert np.isnan(out[0])
    assert out[1] == len(pd.bdate_range("1994-01-05", "1994-12-30"))


def test_past_year_sum_skips_holidays_naturally():
    # Missing dates (holidays on a trading-day index) just contribute nothing
    idx = pd.bdate_range("1993-01-04", "1994-03-31").drop(pd.Timestamp("1993-07-05"))
    daily = pd.Series(1.0, index=idx)
    full = pd.Series(1.0, index=pd.bdate_range("1993-01-04", "1994-03-31"))
    m = ["1994-03-22"]
    assert t9.past_year_sums(full, m)[0] - t9.past_year_sums(daily, m)[0] == 1


# ---- Decline definitions -----------------------------------------------------


@pytest.fixture
def random_panel():
    rng = np.random.default_rng(0)
    idx = pd.bdate_range("2000-01-03", periods=800, name="date")
    mkt = pd.Series(rng.normal(0.0004, 0.01, len(idx)), index=idx)
    return pd.DataFrame(
        {"mkt": mkt, "rf": 0.0, "xret": mkt, "week_group": "even", "cycle_week": 0.0},
        index=idx,
    )


def test_lookback_returns_use_footnote_18_lengths(random_panel):
    p = rv.add_lookback_returns(random_panel)
    m = random_panel["mkt"].to_numpy()
    assert p["past_week"].iloc[100] == pytest.approx(np.prod(1 + m[95:100]) - 1)
    assert p["past_month"].iloc[100] == pytest.approx(np.prod(1 + m[78:100]) - 1)
    assert p["past_quarter"].iloc[100] == pytest.approx(np.prod(1 + m[35:100]) - 1)
    assert p["past_quarter"].iloc[:65].isna().all() and pd.notna(
        p["past_quarter"].iloc[65]
    )


def test_decline_definitions_are_nested(random_panel):
    p = rv.add_lookback_returns(random_panel)
    f = rv.add_decline_flags(p, rv.decline_breakpoints(p))
    assert (f["decline_3"] <= f["decline_2"]).all()
    assert (f["decline_2"] <= f["decline_1"]).all()
    has_week = p["past_week"].notna()
    assert f.loc[has_week, "decline_1"].mean() == pytest.approx(0.2, abs=0.005)
    assert not f.loc[~has_week, "decline_1"].any()  # no look-back, no flag


# ---- Assembling and estimating Table 9 --------------------------------------


def test_build_table9_frame_sums_even_decline_days_only():
    idx = pd.bdate_range("1993-01-01", "1995-12-29", name="date")
    panel = pd.DataFrame({"xret": 0.001, "week_group": "odd"}, index=idx)
    mondays = idx.dayofweek == 0
    panel.loc[mondays, "week_group"] = "even"
    panel["decline_1"] = True  # every day, but only even (Monday) days count
    panel["decline_2"] = mondays & (idx.day <= 7)  # first Monday of each month
    panel["decline_3"] = False
    t = _target([("1993-01-01", 3.0)])
    meetings = ["1994-02-04", "1994-03-22", "1994-05-17", "1994-07-06", "1995-01-31"]
    f = t9.build_table9_frame(panel, t, meetings, start="1994-01-01", end="1994-12-31")
    assert len(f) == 4  # 1995 meeting outside the sample
    m = pd.Timestamp("1994-07-06")
    window = idx[(idx > m - pd.DateOffset(years=1)) & (idx < m)]
    assert f.loc[m, "x1"] == pytest.approx(0.001 * (window.dayofweek == 0).sum())
    assert f.loc[m, "x2"] == pytest.approx(
        0.001 * ((window.dayofweek == 0) & (window.day <= 7)).sum()
    )
    assert f.loc[m, "x3"] == 0


def test_first_sample_meetings_take_changes_from_earlier_meetings():
    idx = pd.bdate_range("1993-01-01", "1994-12-30", name="date")
    panel = pd.DataFrame({"xret": 0.0, "week_group": "even"}, index=idx)
    for k in (1, 2, 3):
        panel[f"decline_{k}"] = False
    t = _target([("1993-01-01", 3.0), ("1993-11-16", 3.25), ("1994-02-04", 3.5)])
    meetings = ["1993-09-23", "1993-11-16", "1993-12-21", "1994-02-04", "1994-03-22"]
    f = t9.build_table9_frame(panel, t, meetings, start="1994-01-01", end="1994-12-31")
    assert list(f.index) == list(pd.to_datetime(["1994-02-04", "1994-03-22"]))
    assert f.index.name == "meeting"
    # y for February 1994 is measured from December 1993; its lags come from
    # the November and September 1993 meetings, so no sample row is lost.
    assert f.loc["1994-02-04", ["y", "y_lag1", "y_lag2"]].tolist() == [0.25, 0.0, 0.25]
    assert f[["y", "y_lag1", "y_lag2"]].notna().all().all()


def test_table9_versions_match_the_printed_tables():
    # The working paper the course links is the primary target.
    assert t9.PRIMARY_VERSION == "working_paper"
    assert (t9.HAC_LAGS, t9.PAPER_TABLE9_N) == (8, 117)
    published = t9.TABLE9_VERSIONS["published"]
    assert (published["hac_lags"], published["n"], published["history"]) == (7, 120, True)
    assert t9.TABLE9_VERSIONS["working_paper"]["history"] is False


def test_working_paper_drops_the_first_three_meetings():
    idx = pd.bdate_range("1993-01-01", "1994-12-30", name="date")
    panel = pd.DataFrame({"xret": 0.0, "week_group": "even"}, index=idx)
    for k in (1, 2, 3):
        panel[f"decline_{k}"] = False
    t = _target([("1993-01-01", 3.0), ("1994-02-04", 3.25), ("1994-05-17", 3.75)])
    meetings = ["1993-11-16", "1993-12-21", "1994-02-04", "1994-03-22", "1994-05-17", "1994-07-06"]
    f = t9.build_table9_frame(panel, t, meetings, "1994-01-01", "1994-12-31", history=False)
    # No change for the first sample meeting, and no lags until the fourth.
    assert f["y"].isna().tolist() == [True, False, False, False]
    assert f[["y", "y_lag1", "y_lag2"]].notna().all(axis=1).tolist() == [False, False, False, True]


def _regression_frame(n=300, seed=1):
    rng = np.random.default_rng(seed)
    f = pd.DataFrame(
        {
            "y_lag1": rng.normal(0, 0.25, n),
            "y_lag2": rng.normal(0, 0.25, n),
            "x1": rng.normal(0, 0.05, n),
            "x2": rng.normal(0, 0.05, n),
            "x3": rng.normal(0, 0.05, n),
        },
        index=pd.date_range("1994-01-01", periods=n, freq="45D"),
    )
    f["y"] = (
        0.02
        + 0.3 * f["y_lag1"]
        + 0.3 * f["y_lag2"]
        - 1.0 * f["x1"]
        + rng.normal(0, 0.01, n)
    )
    return f


def test_run_table9_recovers_coefficients():
    res = t9.run_table9(_regression_frame())
    assert [r["column"] for r in res] == [1, 2, 3]
    c = res[0]["coef"]
    assert c["x"] == pytest.approx(-1.0, abs=0.05)
    assert c["y_lag1"] == pytest.approx(0.3, abs=0.02)
    assert c["const"] == pytest.approx(0.02, abs=0.005)
    assert res[0]["nobs"] == 300


def test_run_table9_drops_rows_missing_lags():
    f = _regression_frame()
    f.iloc[:3, f.columns.get_loc("y_lag2")] = np.nan
    assert t9.run_table9(f)[0]["nobs"] == 297


def test_table9_outputs():
    res = t9.run_table9(_regression_frame())
    tex = t9.table9_to_latex(res, "note")
    assert r"\begin{tabular}{lccc}" in tex and "[" in tex and "N (FOMC meetings)" in tex
    tidy = t9.table9_to_frame(res, with_paper=True)
    assert set(tidy["term"]) == {"const", "y_lag1", "y_lag2", "x"}
    assert (
        tidy.loc[(tidy["column"] == 3) & (tidy["term"] == "x"), "paper_coef"].item()
        == -1.275
    )
