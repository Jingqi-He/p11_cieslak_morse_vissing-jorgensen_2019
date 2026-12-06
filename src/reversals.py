"""Stock return reversals over the FOMC cycle (Part D, Figure 4).

The paper sorts every trading day ``t`` into quintiles of the 5-day excess
return over days ``t-5`` to ``t-1``, with breakpoints computed over the whole
sample without conditioning on FOMC cycle time. For each quintile it then
compares the average day-``t`` excess return on even-week and odd-week days
(Panel A) and by individual even week (Panel B). In the 1994-2016 sample, the
text reports lowest-quintile averages of about 30 bps on even-week days and
about -5 bps on odd-week days.

Conventions used here (the paper's, via Part A's shared calendar):

- Days are counted on the Monday-Friday grid. Market holidays and closures are
  rows with zero stock and T-bill return, exactly as in Part B's Figure 1.
- A multi-day excess return is the buy-and-hold stock return minus the
  buy-and-hold T-bill return over the same days, with the stock return
  rebuilt as market excess + risk-free.
- Windows are computed on the full return history *before* a sample is cut,
  so the first days of a sample still get a complete look-back.
- Even weeks are 0, 2, 4 and 6; odd weeks are -1, 1, 3 and 5. Days outside
  Part A's paper window (beyond day 33; ``cycle_week`` missing) and days
  without a label are dropped from the comparisons.

All returns are decimals (0.01 = 1%) unless a column name ends in ``_bps``.
"""

from statistics import NormalDist

import numpy as np
import pandas as pd

EVEN_WEEKS = (0, 2, 4, 6)
ODD_WEEKS = (-1, 1, 3, 5)
PAST_WINDOW = (-5, -1)

# Look-backs for "market decline" definitions (paper footnote 18: a month is
# 22 days and three months 65 days). A day follows a decline under definition
# k if its excess return over every look-back listed for k is in the lowest
# quintile of that look-back.
LOOKBACK_DAYS = {"week": 5, "month": 22, "quarter": 65}
DECLINE_DEFINITIONS = {
    1: ("week",),
    2: ("week", "month"),
    3: ("week", "month", "quarter"),
}
FORWARD_WINDOW = (0, 4)
N_QUANTILES = 5

# Reported in the text of the 1994-2016 version of the paper, for side-by-side
# comparison (not used in tests). Keys match ``reversal_decomposition`` output.
PAPER_DECOMPOSITION_1994_2016 = {
    "n_days": 5997,
    "total_even_log": 2.72,
    "lowest_quintile_even_log": 1.62,
    "other_even_log": 1.10,
    "n_other_even_days": 2238,
    "counterfactual_paper": 0.275,
    "reversal_share_paper": 0.49,
}
# Figure 4 Panel A, lowest quintile, day-t excess return in bps (approximate,
# as quoted in the text).
PAPER_FIGURE4A_1994_2016_BPS = {(1, "even"): 30.0, (1, "odd"): -5.0}


def prepare_daily_panel(factors, calendar):
    """Put Part B's daily factors on the weekday grid and attach Part A's labels.

    Parameters
    ----------
    factors : pd.DataFrame
        ``clean_fama_french.read_daily_factors`` output: indexed by trading
        date with decimal ``market_excess`` and ``risk_free``. It may start
        before the calendar; earlier weekdays are only used for look-backs.
        A weekday without a return must be an NYSE closure, otherwise this
        raises.
    calendar : pd.DataFrame
        Part A's ``fomc_calendar_daily`` frame (``date``, ``cycle_day``,
        ``cycle_week``, ``is_market_holiday``), a continuous Monday-Friday grid.

    Returns
    -------
    pd.DataFrame
        Indexed by weekday with ``xret`` (day-t excess return), ``rf``,
        ``mkt``, ``is_holiday``, ``cycle_day``, ``cycle_week`` and
        ``week_group`` ("even", "odd" or NaN).
    """
    missing = {"market_excess", "risk_free"} - set(factors.columns)
    if missing:
        raise ValueError(f"Factor data missing columns {sorted(missing)}")
    if not factors.index.is_monotonic_increasing or factors.index.has_duplicates:
        raise ValueError("Factor index must be sorted and unique.")
    weekend = factors.index.dayofweek >= 5
    if weekend.any():
        raise ValueError(
            f"{weekend.sum()} weekend dates in the factor data (the NYSE traded on "
            f"Saturdays until 1952; last one here is {factors.index[weekend].max():%Y-%m-%d}). "
            "Trim the factors to start after them."
        )
    if factors["market_excess"].abs().max() > 1:
        raise ValueError("Daily excess returns above 100%: factors must be decimals.")

    cal = calendar.set_index("date", verify_integrity=True).sort_index()
    if not cal.index.equals(pd.bdate_range(cal.index.min(), cal.index.max())):
        raise ValueError("Part A must supply a continuous Monday-Friday date grid")

    days = pd.bdate_range(factors.index.min(), factors.index.max(), name="date")
    panel = pd.DataFrame(
        {"xret": factors["market_excess"], "rf": factors["risk_free"]}
    ).reindex(days)
    # Closures come from the NYSE calendar everywhere: Part A's flag inside its
    # calendar and the same pandas-market-calendars source in the look-back
    # before it, so a missing return on a trading day is never mistaken for a
    # holiday.
    inside = (days >= cal.index.min()) & (days <= cal.index.max())
    closed = pd.Series(False, index=days)
    closed[inside] = cal.loc[days[inside], "is_market_holiday"].astype(bool).to_numpy()
    if (~inside).any():
        closed[~inside] = nyse_closed(days[~inside])
    gaps = days[panel["xret"].isna().to_numpy() & ~closed.to_numpy()]
    if len(gaps):
        raise ValueError(
            f"Missing Fama-French returns on {len(gaps)} trading days, e.g. {gaps[0]:%Y-%m-%d}"
        )
    panel["is_holiday"] = closed
    panel.loc[closed, ["xret", "rf"]] = 0.0
    panel["mkt"] = panel["xret"] + panel["rf"]
    panel = panel.join(cal[["cycle_day", "cycle_week"]], how="left")
    panel["cycle_week"] = panel["cycle_week"].astype("Float64").astype(float)
    panel["week_group"] = label_week_group(panel["cycle_week"])
    return panel


def nyse_closed(dates):
    """True for weekdays without an NYSE session (same source as Part A)."""
    import pandas_market_calendars as mcal

    sessions = (
        mcal.get_calendar("NYSE")
        .valid_days(start_date=dates.min(), end_date=dates.max())
        .tz_localize(None)
    )
    return ~pd.DatetimeIndex(dates).isin(sessions)


def label_week_group(cycle_week, even_weeks=EVEN_WEEKS, odd_weeks=ODD_WEEKS):
    """Map cycle weeks to "even" or "odd"; NaN for unlabeled days and weeks outside -1..6."""
    group = pd.Series(np.nan, index=cycle_week.index, dtype=object)
    group[cycle_week.isin(even_weeks)] = "even"
    group[cycle_week.isin(odd_weeks)] = "odd"
    return group


def window_excess_return(mkt, rf, start, end):
    """Buy-and-hold excess return over rows ``t+start`` .. ``t+end``.

    ``start=-5, end=-1`` gives the past-week return used for sorting;
    ``start=0, end=4`` gives the 5-day return from day t onward. Windows that
    run past either end of the series are NaN.
    """
    if end < start:
        raise ValueError("end must be >= start")
    length = end - start + 1
    log_mkt = np.log1p(mkt).rolling(length, min_periods=length).sum().shift(-end)
    log_rf = np.log1p(rf).rolling(length, min_periods=length).sum().shift(-end)
    return np.expm1(log_mkt) - np.expm1(log_rf)


def add_window_returns(panel, past_window=PAST_WINDOW, forward_window=FORWARD_WINDOW):
    """Add ``past_xret`` and ``fwd_xret`` columns (computed on the full panel)."""
    return panel.assign(
        past_xret=window_excess_return(panel["mkt"], panel["rf"], *past_window),
        fwd_xret=window_excess_return(panel["mkt"], panel["rf"], *forward_window),
    )


def quantile_breakpoints(x, n=N_QUANTILES):
    """Interior breakpoints that split ``x`` into ``n`` equal-count groups."""
    probs = np.arange(1, n) / n
    return x.dropna().quantile(probs).to_numpy()


def assign_quantile(x, breakpoints):
    """Label each value 1..n given interior breakpoints (1 = lowest).

    Bins are right-closed like ``pd.qcut``: a value equal to a breakpoint goes
    to the lower group. Passing breakpoints from another sample lets you keep
    the original 1994-2016 cutoffs fixed when sorting out-of-sample days.
    """
    bins = np.concatenate([[-np.inf], np.asarray(breakpoints, dtype=float), [np.inf]])
    codes = pd.cut(x, bins=bins, labels=False, right=True)
    return (codes + 1).astype("Int64")


def sample(panel, start=None, end=None):
    """Rows with ``start <= date <= end`` (either bound optional)."""
    start = pd.Timestamp(start) if start is not None else panel.index.min()
    end = pd.Timestamp(end) if end is not None else panel.index.max()
    return panel.loc[start:end]


def grouped_means(df, by, value, ci_level=0.95):
    """Mean, standard error, normal-approximation CI and count by group."""
    z = NormalDist().inv_cdf(0.5 + ci_level / 2)
    g = df.groupby(by, observed=True)[value]
    out = g.agg(mean="mean", std="std", n="count").reset_index()
    out["se"] = out["std"] / np.sqrt(out["n"])
    out["ci_low"] = out["mean"] - z * out["se"]
    out["ci_high"] = out["mean"] + z * out["se"]
    return out.drop(columns="std")


def sortable_days(panel):
    """Days that enter the sorts: labeled by Part A and with a full look-back."""
    return panel[panel["week_group"].notna() & panel["past_xret"].notna()]


def sorting_breakpoints(panel):
    """Quintile breakpoints of the past-week return over a panel's sortable days."""
    return quantile_breakpoints(sortable_days(panel)["past_xret"])


def add_quintile(panel, breakpoints):
    """Attach ``quintile`` (1-5, NaN where ``past_xret`` is missing)."""
    return panel.assign(quintile=assign_quantile(panel["past_xret"], breakpoints))


def _sorted_sample(panel, breakpoints=None):
    """Keep sortable days and attach quintiles."""
    df = sortable_days(panel).copy()
    if breakpoints is None:
        breakpoints = quantile_breakpoints(df["past_xret"])
    df["quintile"] = assign_quantile(df["past_xret"], breakpoints)
    return df, breakpoints


def add_lookback_returns(panel, lookbacks=LOOKBACK_DAYS):
    """Add ``past_<name>``: excess return over days t-L..t-1 for each look-back."""
    cols = {
        f"past_{name}": window_excess_return(panel["mkt"], panel["rf"], -days, -1)
        for name, days in lookbacks.items()
    }
    return panel.assign(**cols)


def decline_breakpoints(panel, lookbacks=LOOKBACK_DAYS):
    """Quintile breakpoints of each look-back return over a panel's labeled days."""
    days = panel[panel["week_group"].notna()]
    return {name: quantile_breakpoints(days[f"past_{name}"]) for name in lookbacks}


def add_decline_flags(panel, breakpoints, definitions=DECLINE_DEFINITIONS):
    """Add boolean ``decline_<k>`` columns for each decline definition."""
    lowest = {
        name: assign_quantile(panel[f"past_{name}"], bp)
        .eq(1)
        .fillna(False)
        .astype(bool)
        for name, bp in breakpoints.items()
    }
    out = panel.copy()
    for k, names in definitions.items():
        flag = pd.Series(True, index=panel.index)
        for name in names:
            flag &= lowest[name]
        out[f"decline_{k}"] = flag
    return out


def figure4_panel_a(panel, breakpoints=None, ci_level=0.95):
    """Average day-t excess return by past-week quintile, even vs odd weeks.

    ``mean_past_xret`` (the x-axis) is the average past-week return in each
    quintile over all days, so the even and odd lines share x positions.
    Returns the table and the breakpoints used.
    """
    df, breakpoints = _sorted_sample(panel, breakpoints)
    x = (
        df.groupby("quintile", observed=True)["past_xret"]
        .mean()
        .rename("mean_past_xret")
    )
    tbl = grouped_means(df, ["quintile", "week_group"], "xret", ci_level)
    tbl = tbl.merge(x.reset_index(), on="quintile")
    return tbl, breakpoints


def figure4_panel_b(
    panel, breakpoints=None, ci_level=0.95, even_weeks=EVEN_WEEKS, odd_weeks=ODD_WEEKS
):
    """Like Panel A, but for each cycle week separately (the paper plots the
    even weeks and the odd weeks in two side-by-side charts)."""
    df, breakpoints = _sorted_sample(panel, breakpoints)
    df["group"] = "week " + df["cycle_week"].astype("Int64").astype(str)
    order = [f"week {w}" for w in (*even_weeks, *odd_weeks)]
    x = (
        df.groupby("quintile", observed=True)["past_xret"]
        .mean()
        .rename("mean_past_xret")
    )
    tbl = grouped_means(df, ["quintile", "group"], "xret", ci_level)
    tbl["group"] = pd.Categorical(tbl["group"], categories=order, ordered=True)
    tbl["parity"] = np.where(
        tbl["group"].isin([f"week {w}" for w in even_weeks]), "even", "odd"
    )
    tbl = tbl.merge(x.reset_index(), on="quintile").sort_values(["group", "quintile"])
    return tbl.reset_index(drop=True), breakpoints


def reversal_decomposition(panel, breakpoints=None, log_return="total"):
    """Share of even-week log returns attributable to even-week reversals.

    Reproduces the paper's back-of-the-envelope calculation: total even-week
    log return is split into even-week days in the lowest past-week
    quintile and all other even-week days. The counterfactual assumes lowest
    quintile days would otherwise have earned a quarter of the other days'
    total (the paper's shortcut, ``other / 4``). A per-day version that scales
    by actual day counts is reported alongside.

    ``log_return="total"`` sums daily ``log(1 + mkt)``, the stock market's
    total return. That reproduces the paper's 2.72 / 1.62 / 1.10 split; log
    excess returns (``"excess"``, ``log(1 + mkt) - log(1 + rf)``) come out
    about 0.25 lower in 1994-2016.
    """
    if log_return not in ("total", "excess"):
        raise ValueError("log_return must be 'total' or 'excess'")
    df, _ = _sorted_sample(panel, breakpoints)
    df["log_ret"] = np.log1p(df["mkt"])
    if log_return == "excess":
        df["log_ret"] -= np.log1p(df["rf"])
    even = df[df["week_group"].eq("even")]
    low = even["quintile"].eq(1)

    total = even["log_ret"].sum()
    low_sum = even.loc[low, "log_ret"].sum()
    other_sum = even.loc[~low, "log_ret"].sum()
    n_low, n_other = int(low.sum()), int((~low).sum())

    cf_paper = other_sum / 4
    cf_per_day = other_sum / n_other * n_low if n_other else np.nan
    return pd.Series(
        {
            "n_days": len(df),
            "total_even_log": total,
            "lowest_quintile_even_log": low_sum,
            "other_even_log": other_sum,
            "n_lowest_quintile_even_days": n_low,
            "n_other_even_days": n_other,
            "counterfactual_paper": cf_paper,
            "reversal_share_paper": (low_sum - cf_paper) / total if total else np.nan,
            "counterfactual_per_day": cf_per_day,
            "reversal_share_per_day": (low_sum - cf_per_day) / total
            if total
            else np.nan,
        }
    )


def even_minus_odd(df):
    """Even-week minus odd-week mean of day-t excess returns, with a robust t-statistic.

    Regresses ``xret`` on a constant and an even-week dummy over the labeled
    days in ``df``. Returns the difference in basis points, its
    heteroskedasticity-robust (HC1) t-statistic and the day counts, or NaN
    values when either group is empty.
    """
    import statsmodels.api as sm  # imported here so dodo.py loads without it

    days = df[df["week_group"].notna()]
    even = days["week_group"].eq("even").astype(float)
    n_even, n_odd = int(even.sum()), int(len(days) - even.sum())
    if n_even == 0 or n_odd == 0:
        return {"diff_bps": np.nan, "tstat": np.nan, "n_even": n_even, "n_odd": n_odd}
    fit = sm.OLS(days["xret"].astype(float), sm.add_constant(even.rename("even"))).fit(cov_type="HC1")
    return {
        "diff_bps": float(fit.params["even"] * 1e4),
        "tstat": float(fit.tvalues["even"]),
        "n_even": n_even,
        "n_odd": n_odd,
    }
