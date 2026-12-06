"""Check Part D's return windows, quintile sorts and Figure 4 tables."""

import numpy as np
import pandas as pd
import pytest

import reversals as rv


def test_window_excess_return_past_and_forward():
    idx = pd.bdate_range("2024-01-01", periods=4)
    mkt = pd.Series([0.01, 0.02, -0.01, 0.03], index=idx)
    rf = pd.Series(0.001, index=idx)

    past = rv.window_excess_return(mkt, rf, -2, -1)
    assert past.iloc[:2].isna().all()
    assert past.iloc[2] == pytest.approx(1.01 * 1.02 - 1.001**2)

    fwd = rv.window_excess_return(mkt, rf, 0, 1)
    assert fwd.iloc[2] == pytest.approx(0.99 * 1.03 - 1.001**2)
    assert np.isnan(fwd.iloc[3])


def test_window_excess_return_rejects_reversed_window():
    s = pd.Series([0.0, 0.0])
    with pytest.raises(ValueError):
        rv.window_excess_return(s, s, 0, -1)


def _factors(start, periods, seed=0):
    """Part B's format: decimal market_excess and risk_free on trading dates."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range(start, periods=periods, name="date")
    return pd.DataFrame(
        {"market_excess": rng.normal(0.0003, 0.011, periods), "risk_free": 0.0001}, index=idx
    )


def _calendar(dates, holidays=()):
    """Part A's format: one row per weekday."""
    dates = pd.DatetimeIndex(dates)
    weeks = np.resize(np.arange(-1, 7), len(dates))
    return pd.DataFrame(
        {
            "date": dates,
            "cycle_day": pd.array(np.zeros(len(dates), dtype=int), dtype="Int64"),
            "cycle_week": pd.array(weeks, dtype="Int64"),
            "is_market_holiday": dates.isin(pd.DatetimeIndex(holidays)),
        }
    )


def test_prepare_daily_panel_uses_decimal_factors():
    f = _factors("1994-01-03", 300)
    panel = rv.prepare_daily_panel(f, _calendar(f.index))
    assert panel["xret"].iloc[0] == f["market_excess"].iloc[0]
    assert panel["mkt"].iloc[0] == pytest.approx(f["market_excess"].iloc[0] + 0.0001)
    assert panel["cycle_week"].dtype == float


def test_prepare_daily_panel_rejects_percent_units():
    f = _factors("1994-01-03", 300) * 100
    with pytest.raises(ValueError, match="decimals"):
        rv.prepare_daily_panel(f, _calendar(f.index))


def test_days_before_the_calendar_are_kept_for_look_backs():
    f = _factors("1993-12-20", 40)
    cal = _calendar(pd.bdate_range("1994-01-03", f.index.max()))
    panel = rv.add_window_returns(rv.prepare_daily_panel(f, cal))
    assert panel.index.min() == pd.Timestamp("1993-12-20")
    assert panel.loc[:"1993-12-31", "week_group"].isna().all()
    first = rv.sample(panel, "1994-01-03")
    assert pd.notna(first["past_xret"].iloc[0])


def test_calendar_must_be_a_continuous_weekday_grid():
    f = _factors("1994-01-03", 20)
    cal = _calendar(f.index).drop(index=5)
    with pytest.raises(ValueError, match="continuous"):
        rv.prepare_daily_panel(f, cal)


def test_holidays_come_from_part_a_and_carry_zero_returns():
    days = pd.bdate_range("2024-01-08", "2024-01-19", name="date")
    f = _factors("2024-01-08", 10).set_axis(days).drop(pd.Timestamp("2024-01-15"))
    panel = rv.prepare_daily_panel(f, _calendar(days, holidays=["2024-01-15"]))
    hol = panel.loc["2024-01-15"]
    assert hol["is_holiday"] and hol["xret"] == 0 and hol["rf"] == 0 and hol["mkt"] == 0
    assert panel["is_holiday"].sum() == 1


def test_missing_return_on_a_trading_day_is_an_error():
    days = pd.bdate_range("2024-01-08", "2024-01-19", name="date")
    f = _factors("2024-01-08", 10).set_axis(days).drop(pd.Timestamp("2024-01-16"))
    with pytest.raises(ValueError, match="Missing Fama-French returns"):
        rv.prepare_daily_panel(f, _calendar(days, holidays=["2024-01-15"]))


def test_factor_row_on_a_calendar_holiday_is_zeroed_like_part_b():
    days = pd.bdate_range("2024-01-08", "2024-01-19", name="date")
    f = _factors("2024-01-08", 10).set_axis(days)
    panel = rv.prepare_daily_panel(f, _calendar(days, holidays=["2024-01-15"]))
    assert panel.loc["2024-01-15", "xret"] == 0


def test_look_back_holidays_before_the_calendar_come_from_nyse():
    # Thanksgiving 1993 is an NYSE closure inside the pre-1994 look-back
    days = pd.bdate_range("1993-11-15", "1994-01-31", name="date")
    f = pd.DataFrame({"market_excess": 0.001, "risk_free": 0.0001}, index=days)
    f = f.drop(pd.Timestamp("1993-11-25"))
    panel = rv.prepare_daily_panel(f, _calendar(pd.bdate_range("1994-01-03", "1994-01-31")))
    assert panel.loc["1993-11-25", "is_holiday"] and panel.loc["1993-11-25", "xret"] == 0
    assert not panel.loc["1993-11-24", "is_holiday"]


def test_missing_look_back_trading_day_is_an_error_not_a_holiday():
    days = pd.bdate_range("1993-11-15", "1994-01-31", name="date")
    f = pd.DataFrame({"market_excess": 0.001, "risk_free": 0.0001}, index=days)
    f = f.drop([pd.Timestamp("1993-11-24"), pd.Timestamp("1993-11-25")])
    with pytest.raises(ValueError, match=r"Missing Fama-French returns on 1 trading days, e\.g\. 1993-11-24"):
        rv.prepare_daily_panel(f, _calendar(pd.bdate_range("1994-01-03", "1994-01-31")))


def test_weekend_factor_rows_are_rejected():
    f = pd.DataFrame(
        {"market_excess": [0.001], "risk_free": [0.0001]}, index=pd.to_datetime(["1950-01-07"])
    )
    with pytest.raises(ValueError, match="Saturdays"):
        rv.prepare_daily_panel(f, _calendar(pd.bdate_range("1950-01-09", periods=3)))


def test_look_back_counts_the_holiday_as_a_day():
    days = pd.bdate_range("2024-01-08", "2024-01-19", name="date")
    f = pd.DataFrame({"market_excess": 0.001, "risk_free": 0.0001}, index=days)
    f = f.drop(pd.Timestamp("2024-01-15"))
    panel = rv.add_window_returns(
        rv.prepare_daily_panel(f, _calendar(days, holidays=["2024-01-15"]))
    )
    # Friday 19th: t-5..t-1 is the 12th-18th, i.e. 4 trading days + the holiday
    assert panel.loc["2024-01-19", "past_xret"] == pytest.approx(1.0011**4 - 1.0001**4)


def test_label_week_group():
    weeks = pd.Series([-1, 0, 1, 2, 3, 4, 5, 6, np.nan, 7, -2])
    out = rv.label_week_group(weeks)
    # unlabeled days and days past week 6 (paper footnote 6) are excluded
    assert out.iloc[8:].isna().all()
    assert out.iloc[:8].tolist() == [
        "odd",
        "even",
        "odd",
        "even",
        "odd",
        "even",
        "odd",
        "even",
    ]
    assert pd.isna(out.iloc[8])


def test_assign_quantile_matches_qcut():
    x = pd.Series(np.random.default_rng(1).normal(size=1001))
    ours = rv.assign_quantile(x, rv.quantile_breakpoints(x))
    theirs = pd.qcut(x, 5, labels=False) + 1
    assert (ours.astype(int) == theirs).all()


def test_assign_quantile_is_right_closed_and_keeps_nan():
    x = pd.Series([0.0, 1e-4, 3.0, 3.1, -5.0, np.nan])
    q = rv.assign_quantile(x, [0.0, 1.0, 2.0, 3.0])
    assert q.iloc[:5].tolist() == [1, 2, 4, 5, 1]
    assert pd.isna(q.iloc[5])


def test_fixed_breakpoints_are_reused_out_of_sample():
    x_new = pd.Series([-1.0, 0.5, 10.0])
    q = rv.assign_quantile(x_new, [0.0, 1.0, 2.0, 3.0])
    assert q.tolist() == [1, 2, 5]


@pytest.fixture
def toy_panel():
    """20 days, past returns 1%..20%, alternating even/odd weeks.

    Each (quintile, week group) cell has exactly two days.
    """
    idx = pd.bdate_range("2000-01-03", periods=20, name="date")
    past = np.arange(1, 21) / 100
    group = np.where(np.arange(20) % 2 == 0, "even", "odd")
    # even days alternate between week 0 and week 2; odd days are week 1
    week = np.where(group == "even", (np.arange(20) // 2) % 2 * 2, 1).astype(float)
    xret = np.zeros(20)
    xret[[0, 2]] = [0.002, 0.004]  # Q1 even
    xret[[1, 3]] = [-0.001, 0.0]  # Q1 odd
    return pd.DataFrame(
        {
            "xret": xret,
            "rf": 0.0,
            "mkt": xret,
            "past_xret": past,
            "fwd_xret": 0.0,
            "cycle_week": week,
            "week_group": group,
        },
        index=idx,
    )


def test_figure4_panel_a_cell_means(toy_panel):
    tbl, bp = rv.figure4_panel_a(toy_panel)
    assert len(bp) == 4
    q1 = tbl[tbl["quintile"] == 1].set_index("week_group")
    assert q1.loc["even", "mean"] == pytest.approx(0.003)
    assert q1.loc["odd", "mean"] == pytest.approx(-0.0005)
    assert q1.loc["even", "n"] == 2
    assert q1.loc["even", "se"] == pytest.approx(0.001)
    assert q1.loc["even", "ci_high"] - q1.loc["even", "mean"] == pytest.approx(
        1.959964 * 0.001, rel=1e-5
    )
    # x-axis is the quintile mean over all four Q1 days
    assert q1["mean_past_xret"].unique().tolist() == [pytest.approx(0.025)]
    assert set(tbl["quintile"]) == {1, 2, 3, 4, 5}


def test_figure4_drops_unlabeled_days(toy_panel):
    toy_panel.loc[toy_panel.index[0], "week_group"] = np.nan
    tbl, _ = rv.figure4_panel_a(toy_panel)
    assert tbl["n"].sum() == 19


def test_figure4_panel_b_groups(toy_panel):
    tbl, _ = rv.figure4_panel_b(toy_panel)
    assert list(tbl["group"].cat.categories) == [
        "week 0",
        "week 2",
        "week 4",
        "week 6",
        "week -1",
        "week 1",
        "week 3",
        "week 5",
    ]
    q1 = tbl[tbl["quintile"] == 1].set_index("group")
    # Q1 even days: day 0 is week 0 (0.002), day 2 is week 2 (0.004)
    assert q1.loc["week 0", "mean"] == pytest.approx(0.002)
    assert q1.loc["week 2", "mean"] == pytest.approx(0.004)
    # odd weeks are shown separately, not pooled
    assert q1.loc["week 1", "n"] == 2
    assert q1.loc["week 1", "parity"] == "odd" and q1.loc["week 0", "parity"] == "even"


def test_reversal_decomposition_arithmetic(toy_panel):
    log_x = np.zeros(20)
    even = np.arange(20) % 2 == 0
    log_x[[0, 2]] = 0.02  # Q1 even days, sum 0.04
    log_x[even & (np.arange(20) >= 4)] = 0.005  # 8 other even days, sum 0.04
    toy_panel["mkt"] = np.expm1(log_x)
    toy_panel["rf"] = 0.0
    d = rv.reversal_decomposition(toy_panel)
    assert d["total_even_log"] == pytest.approx(0.08)
    assert d["lowest_quintile_even_log"] == pytest.approx(0.04)
    assert d["n_lowest_quintile_even_days"] == 2
    assert d["n_other_even_days"] == 8
    assert d["counterfactual_paper"] == pytest.approx(0.01)
    assert d["reversal_share_paper"] == pytest.approx(0.375)
    assert d["reversal_share_per_day"] == pytest.approx(0.375)


def test_paper_benchmarks_are_internally_consistent():
    b = rv.PAPER_DECOMPOSITION_1994_2016
    assert b["lowest_quintile_even_log"] + b["other_even_log"] == pytest.approx(
        b["total_even_log"]
    )
    assert b["other_even_log"] / 4 == pytest.approx(b["counterfactual_paper"])
    share = (b["lowest_quintile_even_log"] - b["counterfactual_paper"]) / b[
        "total_even_log"
    ]
    assert share == pytest.approx(b["reversal_share_paper"], abs=0.005)


def test_decomposition_keys_cover_paper_benchmarks(toy_panel):
    d = rv.reversal_decomposition(toy_panel)
    assert set(rv.PAPER_DECOMPOSITION_1994_2016) <= set(d.index)


def test_decomposition_total_vs_excess(toy_panel):
    toy_panel["mkt"] = 0.001
    toy_panel["rf"] = 0.0001
    total = rv.reversal_decomposition(toy_panel, log_return="total")
    excess = rv.reversal_decomposition(toy_panel, log_return="excess")
    n_even = 10
    assert total["total_even_log"] == pytest.approx(n_even * np.log1p(0.001))
    assert total["total_even_log"] - excess["total_even_log"] == pytest.approx(
        n_even * np.log1p(0.0001)
    )
    with pytest.raises(ValueError):
        rv.reversal_decomposition(toy_panel, log_return="simple")
