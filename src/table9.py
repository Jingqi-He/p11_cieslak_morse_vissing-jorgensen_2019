"""Table 9: predicting fed funds target changes with even-week returns after declines.

One observation per scheduled FOMC meeting in 1994-2008::

    y_m = a + b1 * y_{m-1} + b2 * y_{m-2} + c * X_m + e_m

- ``y_m`` is the target after meeting m minus the target after meeting m-1,
  in percentage points. Intermeeting moves between the two count toward y_m.
- ``X_m`` is the sum of daily excess stock returns (decimals) over the year
  before meeting m, on even-week days that follow a market decline. There is
  one column per decline definition (``reversals.DECLINE_DEFINITIONS``).
- The paper finds c < 0: high even-week returns after declines predict cuts.

Two versions of the paper print different numbers for this table:

- the working paper (February 2018), which the course project description
  links and which is the primary replication target here: the first three
  meetings of 1994 drop out (no prior change or lags), so N = 117;
- the published version (Journal of Finance, 2019), Table IX: the first 1994
  meetings take their changes and lags from late 1993, so N = 120, with
  Newey-West standard errors up to seven lags as its table note states.

``TABLE9_VERSIONS`` holds both specifications and their printed values. Both
use the upper limit of the target range after 2008 and exclude the meeting
day from the look-back; these choices reproduce every column of both tables.
"""

import numpy as np
import pandas as pd

from reversals import DECLINE_DEFINITIONS

# A meeting's decision can take effect up to three calendar days after the
# announcement (``pull_fed_funds_target.align_changes_to_announcements``,
# ``max_lag_days``), so the target must be observed that far past a meeting
# before its post-meeting level is known.
TARGET_SETTLE_DAYS = 3

TABLE9_VERSIONS = {
    "working_paper": {
        "label": "working paper (February 2018), the version the course links",
        "history": False,
        "hac_lags": 8,
        "n": 117,
        "coef": {
            1: {"y_lag1": 0.379, "y_lag2": 0.308, "x": -0.731, "const": 0.021},
            2: {"y_lag1": 0.331, "y_lag2": 0.307, "x": -1.005, "const": 0.022},
            3: {"y_lag1": 0.315, "y_lag2": 0.325, "x": -1.275, "const": 0.021},
        },
        "tstat": {
            1: {"y_lag1": 3.22, "y_lag2": 2.14, "x": -1.33, "const": 0.54},
            2: {"y_lag1": 2.88, "y_lag2": 2.19, "x": -2.32, "const": 0.84},
            3: {"y_lag1": 2.73, "y_lag2": 2.40, "x": -3.10, "const": 0.86},
        },
    },
    "published": {
        "label": "published version (Journal of Finance, 2019), Table IX",
        "history": True,
        "hac_lags": 7,
        "n": 120,
        "coef": {
            1: {"y_lag1": 0.390, "y_lag2": 0.316, "x": -0.806, "const": 0.0335},
            2: {"y_lag1": 0.342, "y_lag2": 0.314, "x": -1.049, "const": 0.0317},
            3: {"y_lag1": 0.326, "y_lag2": 0.332, "x": -1.313, "const": 0.0306},
        },
        "tstat": {
            1: {"y_lag1": 3.45, "y_lag2": 2.17, "x": -1.50, "const": 0.85},
            2: {"y_lag1": 3.07, "y_lag2": 2.22, "x": -2.44, "const": 1.17},
            3: {"y_lag1": 2.92, "y_lag2": 2.44, "x": -3.20, "const": 1.19},
        },
    },
}
PRIMARY_VERSION = "working_paper"
HAC_LAGS = TABLE9_VERSIONS[PRIMARY_VERSION]["hac_lags"]
PAPER_TABLE9 = TABLE9_VERSIONS[PRIMARY_VERSION]["coef"]
PAPER_TABLE9_TSTATS = TABLE9_VERSIONS[PRIMARY_VERSION]["tstat"]
PAPER_TABLE9_N = TABLE9_VERSIONS[PRIMARY_VERSION]["n"]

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


def build_table9_frame(
    panel, target, meeting_dates, start=None, end=None, years=1, history=True
):
    """Assemble the meeting-level data for Table 9.

    ``panel`` needs ``xret``, ``week_group`` and ``decline_<k>`` columns
    (``reversals.add_decline_flags``). Rows are the meetings with
    ``start <= m <= end``. With ``history=True`` (the published version), ``y``
    and its lags are computed over every meeting in ``meeting_dates`` up to
    ``end``, so the first rows take their changes from meetings before
    ``start``. With ``history=False`` (the working paper), changes are computed
    only among the sample's own meetings, so the first three rows have no
    ``y`` or lags and drop out of the regression. Returns
    ``meeting_target_changes`` plus ``x1``, ``x2``, ``x3``.
    """
    meetings = (
        pd.DatetimeIndex(pd.to_datetime(list(meeting_dates))).unique().sort_values()
    )
    if end is not None:
        meetings = meetings[meetings <= pd.Timestamp(end)]
    rows = meetings if start is None else meetings[meetings >= pd.Timestamp(start)]
    changes = meeting_target_changes(target, meetings if history else rows)
    frame = changes.loc[rows].copy()
    frame.index.name = "meeting"
    even = panel["week_group"].eq("even")
    for k in DECLINE_DEFINITIONS:
        daily = panel["xret"].where(even & panel[f"decline_{k}"], 0.0)
        frame[f"x{k}"] = past_year_sums(daily, rows, years=years)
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


def table9_to_frame(results, with_paper=False, version=PRIMARY_VERSION):
    """Tidy table, one row per (column, term); optionally with one version's printed values."""
    printed = TABLE9_VERSIONS[version]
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
                row["paper_coef"] = printed["coef"][r["column"]][term]
                row["paper_tstat"] = printed["tstat"][r["column"]][term]
                row["paper_nobs"] = printed["n"]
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


def table9_to_html(results, note=""):
    """HTML table in the paper's layout for the ChartBook site (body only)."""
    import html

    head = "".join(f"<th>{html.escape(r['name'])}</th>" for r in results)
    rows = []
    for term in ("y_lag1", "y_lag2", "x", "const"):
        label = html.escape(TERM_LABELS[term].replace("$", "").replace("{", "").replace("}", ""))
        coefs = "".join(f"<td>{r['coef'][term]:.3f}</td>" for r in results)
        tstats = "".join(f"<td>[{r['tstat'][term]:.2f}]</td>" for r in results)
        rows.append(f"<tr><td>{label}</td>{coefs}</tr><tr><td></td>{tstats}</tr>")
    nobs = "".join(f"<td>{r['nobs']}</td>" for r in results)
    r2 = "".join(f"<td>{r['r2']:.3f}</td>" for r in results)
    rows.append(f"<tr><td>N (FOMC meetings)</td>{nobs}</tr><tr><td>R-squared</td>{r2}</tr>")
    body = f"<table><thead><tr><th></th>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table>"
    if note:
        body += f'<p class="note">{html.escape(note)}</p>'
    return body
