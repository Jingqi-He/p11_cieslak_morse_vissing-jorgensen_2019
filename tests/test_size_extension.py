"""Check size-spread estimation, sample slicing and weekday alignment."""

import numpy as np
import pandas as pd
import pytest

from build_size_extension import build_panel, estimate_spreads, render_report_summary


def test_size_extension_identifies_periods_and_week_zero():
    rng = np.random.default_rng(42)
    dates = pd.bdate_range("2016-10-01", "2017-03-31")
    weeks = np.resize([-1, 0, 1, 2, 3, 4, 5, 6], len(dates))
    even = np.isin(weeks, [0, 2, 4, 6]).astype(int)
    market = rng.normal(0, 0.01, len(dates))
    effect = np.where(dates.year == 2016, 0.0004, 0.0008)
    spread = 0.0002 + effect * even + market * (0.2 + 0.3 * even)
    spread[weeks == 0] += 0.004
    panel = pd.DataFrame({
        "cycle_week": weeks, "even": even, "market_excess": market,
        "small": market + spread, "large": market, "spread": spread,
    }, index=dates)
    late = panel.iloc[[-1]].copy()
    late.index = pd.to_datetime(["2026-10-01"])
    late["spread"] = 1.0
    results = estimate_spreads(pd.concat([panel, late])).set_index(["Sample", "Specification"])
    for period, year, coefficient in (("1994-2016", 2016, 4.0), ("2017 onward", 2017, 8.0)):
        selected = panel.loc[panel.index.year == year]
        excluded = results.loc[(period, "Exclude week 0")]
        included = results.loc[(period, "Include week 0")]
        assert excluded["Adjusted spread"] == pytest.approx(coefficient)
        assert included["Adjusted spread"] > coefficient
        assert included["N"] == len(selected)
        assert excluded["N"] == selected["cycle_week"].ne(0).sum()
        assert included["Through"] == selected.index.max().date().isoformat()


def test_size_panel_preserves_closures_and_rejects_missing_trading_days():
    dates = pd.bdate_range("2017-01-13", periods=3)
    observed = dates[[0, 2]]
    calendar = pd.DataFrame({
        "date": dates, "cycle_week": [0, 1, 2],
        "in_paper_window": True, "is_even_week": [False, False, True],
        "is_market_holiday": [False, True, False],
    })
    sizes = pd.DataFrame({"small": 0.02, "large": 0.01}, index=observed)
    factors = pd.DataFrame({"risk_free": 0.001, "market_excess": 0.005}, index=observed)
    panel = build_panel(sizes, factors, calendar)
    assert panel.index.equals(dates)
    assert panel.loc[dates[1], ["small", "large", "risk_free", "market_excess"]].eq(0).all()
    assert panel["even"].tolist() == [0, 0, 1]
    with pytest.raises(ValueError, match="2017-01-13"):
        build_panel(sizes.iloc[1:], factors, calendar)


def test_report_findings_track_estimates_and_confidence_intervals():
    results = pd.DataFrame({
        "Sample": ["1994-2016", "1994-2016", "2017 onward", "2017 onward"],
        "Specification": ["Include week 0", "Exclude week 0"] * 2,
        "Adjusted spread": [3.1, 4.2, 1.3, -2.4],
        "95% lower": [-1.0, -2.0, 0.0, -5.0],
        "95% upper": [5.0, 6.0, 4.0, 1.0],
    })
    summary = render_report_summary(results.iloc[::-1])
    assert "$3.10$ (1994--2016) and $1.30$ (2017 onward)" in summary
    assert "$4.20$ and $-2.40$" in summary
    assert r"All 4 95\% confidence intervals include zero" in summary
    assert "inconclusive" in summary

    results.loc[0, "95% lower"] = 0.1
    results.loc[1, "95% upper"] = np.nan
    summary = render_report_summary(results)
    assert r"2 of the 3 available 95\% confidence intervals include zero" in summary
    assert "inconclusive" not in summary
