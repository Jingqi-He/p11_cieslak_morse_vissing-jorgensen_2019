"""Table 9: predicting fed funds target changes with even-week returns after declines.

The paper's design (1994-2008, one observation per scheduled FOMC meeting)::

    y_m = a + b1 * y_{m-1} + b2 * y_{m-2} + c * X_m + e_m

- ``y_m`` is the target after meeting m minus the target after meeting m-1,
  in percentage points. Intermeeting moves between the two count toward y_m.
- ``X_m`` is the sum of daily excess stock returns (decimals) over the year
  before meeting m, on even-week days that follow a market decline. There is
  one column per decline definition (``reversals.DECLINE_DEFINITIONS``).
- The paper finds c < 0: high even-week returns after declines predict cuts.

Choices that reproduce the paper's coefficients and t-statistics (checked
against all three columns; see the Part D docs):

- In the target-range period, the target is the upper limit of the range.
- The look-back is ``m - 1 year < d < m``: the meeting day itself is excluded.
- ``y`` uses only meetings inside the sample, so the first meeting has no
  ``y`` and, with two lags, N = number of meetings - 3 (117 for 1994-2008).
- Newey-West standard errors with 8 lags (one year of meetings).
"""

import numpy as np
import pandas as pd

from reversals import DECLINE_DEFINITIONS

HAC_LAGS = 8
# A meeting's decision can take effect up to three calendar days after the
# announcement (``pull_fed_funds_target.align_changes_to_announcements``,
# ``max_lag_days``), so the target must be observed that far past a meeting
# before its post-meeting level is known.
TARGET_SETTLE_DAYS = 3

PAPER_TABLE9 = {
    1: {"y_lag1": 0.379, "y_lag2": 0.308, "x": -0.731, "const": 0.021},
    2: {"y_lag1": 0.331, "y_lag2": 0.307, "x": -1.005, "const": 0.022},
    3: {"y_lag1": 0.315, "y_lag2": 0.325, "x": -1.275, "const": 0.021},
}
PAPER_TABLE9_TSTATS = {
    1: {"y_lag1": 3.22, "y_lag2": 2.14, "x": -1.33, "const": 0.54},
    2: {"y_lag1": 2.88, "y_lag2": 2.19, "x": -2.32, "const": 0.84},
    3: {"y_lag1": 2.73, "y_lag2": 2.40, "x": -3.10, "const": 0.86},
}
PAPER_TABLE9_N = 117

COLUMN_NAMES = {
    1: "(1) Decline: last week",
    2: "(2) Decline: week and month",
    3: "(3) Decline: week, month, 3 months",
}


def meeting_target_changes(target, meeting_dates, settle_days=TARGET_SETTLE_DAYS):
    """Target after each meeting, its change since the previous meeting, and two lags.

    Parameters
    ----------
    target : pd.Series
        Calendar-day target level, dated by announcement.
    meeting_dates : iterable of dates
        Scheduled announcement dates, all inside the sample.
    settle_days : int
        Calendar days the target must be observed past a meeting. Meetings
        closer than this to the last observation (including meetings after it)
        get a missing level rather than a forward-filled one, so an old FRED
        cache can never turn an unobserved decision into a zero change.

    Returns
    -------
    pd.DataFrame
        Indexed by meeting date with ``target_after``, ``y``, ``y_lag1`` and
        ``y_lag2``. The first meeting has no ``y``.
    """
    meetings = (
        pd.DatetimeIndex(pd.to_datetime(list(meeting_dates))).unique().sort_values()
    )
    target = target.sort_index()
    observed_through = target.last_valid_index()
    level = target.reindex(meetings, method="ffill")
    if observed_through is None:
        level[:] = np.nan
    else:
        level[meetings + pd.Timedelta(days=settle_days) > observed_through] = np.nan
    out = pd.DataFrame({"target_after": level.to_numpy()}, index=meetings)
    out.index.name = "meeting"
    out["y"] = out["target_after"].diff()
    out["y_lag1"] = out["y"].shift(1)
    out["y_lag2"] = out["y"].shift(2)
    return out


def past_year_sums(daily, meeting_dates, years=1, include_meeting_day=False):
    """Sum ``daily`` over ``m - years < d < m`` for each meeting m.

    With ``include_meeting_day=True`` the window is ``m - years < d <= m``.
    Meetings whose window starts before the first date in ``daily`` get NaN,
    so an incomplete year is never silently summed.
    """
    daily = daily.sort_index()
    idx = daily.index
    csum = np.concatenate([[0.0], daily.fillna(0.0).to_numpy(dtype=float).cumsum()])
    out = []
    for m in pd.DatetimeIndex(pd.to_datetime(list(meeting_dates))):
        start = m - pd.DateOffset(years=years)
        if len(idx) == 0 or start < idx[0]:
            out.append(np.nan)
            continue
        lo = idx.searchsorted(start, side="right")  # first date > start
        hi = idx.searchsorted(m, side="right" if include_meeting_day else "left")
        out.append(csum[hi] - csum[lo] if hi > lo else 0.0)
    return np.asarray(out)


def build_table9_frame(panel, target, meeting_dates, start=None, end=None, years=1):
    """Assemble the meeting-level data for Table 9.

    ``panel`` needs ``xret``, ``week_group`` and ``decline_<k>`` columns
    (``reversals.add_decline_flags``). Only meetings with
    ``start <= m <= end`` are used. Returns ``meeting_target_changes`` plus
    ``x1``, ``x2``, ``x3``.
    """
    meetings = (
        pd.DatetimeIndex(pd.to_datetime(list(meeting_dates))).unique().sort_values()
    )
    if start is not None:
        meetings = meetings[meetings >= pd.Timestamp(start)]
    if end is not None:
        meetings = meetings[meetings <= pd.Timestamp(end)]
    frame = meeting_target_changes(target, meetings)
    even = panel["week_group"].eq("even")
    for k in DECLINE_DEFINITIONS:
        daily = panel["xret"].where(even & panel[f"decline_{k}"], 0.0)
        frame[f"x{k}"] = past_year_sums(daily, meetings, years=years)
    return frame


def run_table9(frame, hac_lags=HAC_LAGS):
    """One regression per decline definition; returns a list of result dicts."""
    import statsmodels.api as sm  # imported here so dodo.py loads without it

    results = []
    for k in DECLINE_DEFINITIONS:
        df = frame[["y", "y_lag1", "y_lag2", f"x{k}"]].dropna()
        if len(df) < 6:
            continue
        X = sm.add_constant(
            df[["y_lag1", "y_lag2", f"x{k}"]].rename(columns={f"x{k}": "x"})
        )
        fit = sm.OLS(df["y"], X).fit(cov_type="HAC", cov_kwds={"maxlags": hac_lags})
        results.append(
            {
                "column": k,
                "name": COLUMN_NAMES[k],
                "coef": fit.params,
                "tstat": fit.tvalues,
                "nobs": int(fit.nobs),
                "r2": fit.rsquared,
                "first_meeting": df.index.min(),
                "last_meeting": df.index.max(),
            }
        )
    return results


def table9_to_frame(results, with_paper=False):
    """Tidy table, one row per (column, term); optionally with the paper's values."""
    rows = []
    for r in results:
        for term in r["coef"].index:
            row = {
                "column": r["column"],
                "term": term,
                "coef": r["coef"][term],
                "tstat": r["tstat"][term],
                "nobs": r["nobs"],
                "r2": r["r2"],
            }
            if with_paper:
                row["paper_coef"] = PAPER_TABLE9[r["column"]][term]
                row["paper_tstat"] = PAPER_TABLE9_TSTATS[r["column"]][term]
                row["paper_nobs"] = PAPER_TABLE9_N
            rows.append(row)
    return pd.DataFrame(rows)


TERM_LABELS = {
    "y_lag1": "$y_{m-1}$",
    "y_lag2": "$y_{m-2}$",
    "x": "Even-week excess return on decline days, past year",
    "const": "Constant",
}


def table9_to_latex(results, note=""):
    """Booktabs tabular in the paper's layout: coefficients with t-stats in brackets."""
    lines = [
        r"\begin{tabular}{l" + "c" * len(results) + "}",
        r"\toprule",
        " & ".join(["", *[r["name"] for r in results]]) + r" \\",
        r"\midrule",
    ]
    for term in ("y_lag1", "y_lag2", "x", "const"):
        coefs = [f"{r['coef'][term]:.3f}" for r in results]
        tstats = [f"[{r['tstat'][term]:.2f}]" for r in results]
        lines.append(" & ".join([TERM_LABELS[term], *coefs]) + r" \\")
        lines.append(" & ".join(["", *tstats]) + r" \\")
    lines += [
        r"\midrule",
        " & ".join(["N (FOMC meetings)", *[str(r["nobs"]) for r in results]]) + r" \\",
        " & ".join(["$R^2$", *[f"{r['r2']:.3f}" for r in results]]) + r" \\",
        r"\bottomrule",
        r"\end{tabular}",
    ]
    if note:
        lines.append("% " + note)
    return "\n".join(lines) + "\n"
