"""Exercise the Table 2 data and regression conventions on small inputs."""

import numpy as np
import pandas as pd
import pytest

from build_table2 import fit_table2, matched_source_regressions
from prepare_table2 import align_returns, ftse_returns_from_levels
from pull_table2_wrds import FTSE_TICKERS


def test_next_weekday_is_aligned_before_filtering_the_paper_window():
    dates = pd.to_datetime(["2016-12-23", "2016-12-26", "2016-12-27"])
    calendar = pd.DataFrame({"date": dates, "cycle_week": [2, None, 3], "in_paper_window": [True, False, True]})
    returns = pd.DataFrame({"date": dates, "developed_ex_us": [0.1, 0.6, 0.9], "emerging": [0.2, 0.7, 1.1]})

    result = align_returns(calendar, returns)

    assert result.at[0, "developed_ex_us_t_plus_1"] == 0.6
    assert result.at[0, "emerging_t_plus_1"] == 0.7
    assert pd.isna(result.at[2, "emerging_t_plus_1"])


def test_ftse_returns_use_percentage_points_and_do_not_bridge_quote_gaps():
    levels = pd.DataFrame([
        (ticker, "USD", pd.Timestamp(day), price)
        for ticker in FTSE_TICKERS.values()
        for day, price in [("2026-01-08", 100), ("2026-01-09", 102), ("2026-01-13", 108), ("2026-01-14", 108)]
    ], columns=["dsindexmnem", "isocurrcode", "valuedate", "pi_"])

    result = ftse_returns_from_levels(levels).set_index("date")

    assert result.loc["2026-01-09", "emerging"] == pytest.approx(2)
    assert result.loc["2026-01-12", "emerging_missing_quote"]
    assert result.loc["2026-01-13", "emerging_after_gap"]
    assert pd.isna(result.loc["2026-01-13", "emerging"])
    assert result.loc["2026-01-14", "emerging"] == 0


def test_both_models_compare_even_weeks_to_the_odd_week_mean():
    weeks = np.tile(np.arange(-1, 7), 6)
    even_effect = pd.Series(weeks).map({0: 0.2, 2: 0.3, 4: 0.5, 6: 0.7}).fillna(0)
    outcome = 0.1 + even_effect + np.repeat([-0.04, -0.03, -0.01, 0.01, 0.03, 0.04], 8)
    frame = pd.DataFrame({"date": pd.bdate_range("2000-01-03", periods=len(weeks)),
        "cycle_week": weeks, "in_paper_window": True,
        "developed_ex_us_t_plus_1": outcome,
        "emerging_t_plus_1": outcome * 2})

    results = fit_table2(frame).set_index(["column", "term"])

    assert results.loc[(1, "const"), "coefficient"] == pytest.approx(0.1)
    assert results.loc[(1, "weeks_2_4_6"), "coefficient"] == pytest.approx(0.5)
    assert results.loc[(2, "week_2"), "coefficient"] == pytest.approx(0.3)
    assert results.loc[(4, "week_6"), "coefficient"] == pytest.approx(1.4)
    assert results["observations"].eq(len(weeks)).all()


def test_source_comparison_uses_common_dates_for_both_sources():
    weeks = np.tile(np.arange(-1, 7), 6)
    market_returns = weeks * 0.1 + np.linspace(-0.2, 0.2, len(weeks))
    msci = pd.DataFrame({"date": pd.bdate_range("2000-01-03", periods=len(weeks)),
        "cycle_week": weeks, "in_paper_window": True,
        "developed_ex_us_t_plus_1": market_returns,
        "emerging_t_plus_1": market_returns * 2})
    ftse = msci.copy()
    ftse["emerging_t_plus_1"] += 0.03
    msci.at[0, "developed_ex_us_t_plus_1"] = np.nan
    ftse.at[1, "emerging_t_plus_1"] = np.nan

    results = matched_source_regressions(msci, ftse)

    assert results["observations"].eq(len(weeks) - 2).all()
    difference = results.loc[results["source"].eq("FTSE minus MSCI")].set_index(["column", "term"])
    assert difference.loc[(3, "const"), "coefficient"] == pytest.approx(0.03)
    assert difference.loc[(3, "week_0"), "coefficient"] == pytest.approx(0)
