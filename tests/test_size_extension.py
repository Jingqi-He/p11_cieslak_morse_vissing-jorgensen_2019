"""Check the size-spread estimates and meeting-week exclusion."""

import numpy as np
import pandas as pd
import pytest

from build_size_extension import estimate_spreads


def test_size_extension_estimates_the_conditional_even_week_spread():
    rng = np.random.default_rng(42)
    dates = pd.bdate_range("2016-10-01", "2017-03-31")
    weeks = np.resize([-1, 0, 1, 2, 3, 4, 5, 6], len(dates))
    even = np.isin(weeks, [0, 2, 4, 6]).astype(int)
    market = rng.normal(0, 0.01, len(dates))
    spread = 0.0002 + 0.0004 * even + market * (0.2 + 0.3 * even)
    panel = pd.DataFrame({
        "cycle_week": weeks, "even": even, "market_excess": market,
        "small": market + spread, "large": market, "spread": spread,
    }, index=dates)
    results = estimate_spreads(panel)
    assert results["Adjusted spread"].tolist() == pytest.approx([4.0] * 4)
    assert results.loc[results["Specification"].eq("Exclude week 0"), "N"].sum() == (weeks != 0).sum()
