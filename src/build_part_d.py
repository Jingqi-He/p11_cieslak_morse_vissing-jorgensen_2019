"""Part D: even-week reversals (Figure 4) and predicting target changes (Table 9).

Inputs, all from the shared pipeline:

- Part B: the Ken French daily factor CSV, read with
  ``clean_fama_french.read_daily_factors``.
- Part A: ``_data/clean/fomc_calendar_daily.parquet`` and
  ``_data/clean/fomc_meetings.parquet``. Part A's own ``build_cycle_calendar``
  extends the labels back to 1993 for Table 9's one-year look-back; the
  extension must equal the published calendar wherever they overlap.
- Part D: ``_data/clean/fed_funds_target.parquet`` (``doit part_d_target``).

Before publishing, the 1994-2016 replication is compared with the paper
(``PAPER``). The checks in ``ACCEPTANCE`` must pass or nothing is written. The
Table 9 coefficients are reported against a tolerance but not enforced, since
they depend on the FRED vintage. Outputs go to ``_output/part_d/`` and are
published together, so a failed run leaves the previous outputs in place.
"""

from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

import reversals as rv
import table9 as t9
from atomic_io import publish_staged_files
from settings import REPLICATION_END_DATE, REPLICATION_START_DATE, config

# Return history: Table 9's one-year look-back from the first 1994 meetings
# reaches into 1993, and the 65-day decline test needs data before that.
HISTORY_START = "1992-01-01"
LABEL_START = "1993-01-01"
# The upper limit of the target range reproduces the paper's Table 9 more
# closely than the midpoint (only December 2008 differs in 1994-2008).
TARGET_COLUMN = "target_upper"
TABLE9_REPLICATION_END = "2008-12-31"
UPDATE_START = "2017-01-01"

# name: (start, end, which quintile breakpoints).
# - "own" re-estimates the cutoffs on the sample itself. The paper sets its
#   cutoffs over its full sample, so the 1994-latest updates rerun that
#   procedure on the longer sample.
# - "replication" holds the 1994-2016 cutoffs fixed. The 2017-latest
#   out-of-sample test needs this, and the 1994-2008 Table 9 replication uses
#   it because the paper sets Table 7's quintiles over 1994-2016.
FIGURE4_SAMPLES = {
    "1994_2016": (REPLICATION_START_DATE, REPLICATION_END_DATE, "own"),
    "1994_latest": (REPLICATION_START_DATE, None, "own"),
    "2017_latest": (UPDATE_START, None, "replication"),
}
TABLE9_SAMPLES = {
    "1994_2008": (REPLICATION_START_DATE, TABLE9_REPLICATION_END, "replication"),
    "1994_latest": (REPLICATION_START_DATE, None, "own"),
}

# Reported in the paper for 1994-2016; Table 9 for 1994-2008. Figure 4 and
# Table 7 are the same in both versions. Table 9 is checked against the working
# paper the course links (t9.PRIMARY_VERSION); the published Table IX is
# reproduced too and reported alongside. (The working paper prints 280
# even-week days for decline definition 2 in Table 7; its own row implies 297,
# which the published table prints.)
PAPER = {
    "n_days": 5997,
    "fig4a_q1_even_bps": 30.0,
    "fig4a_q1_odd_bps": -5.0,
    "total_even_log": 2.72,
    "lowest_quintile_even_log": 1.62,
    "other_even_log": 1.10,
    "n_other_even_days": 2238,
    "reversal_share_paper": 0.49,
    "table7_decline1_days": 1200,
    "table7_decline1_even_days": 557,
    "table7_decline2_days": 630,
    "table7_decline2_even_days": 297,
    "table7_decline3_days": 376,
    "table7_decline3_even_days": 170,
    "table9_n": t9.PAPER_TABLE9_N,
}
PUBLISHED = t9.TABLE9_VERSIONS["published"]
PAPER["table9pub_n"] = PUBLISHED["n"]
for _k in (1, 2, 3):
    for _term in ("y_lag1", "y_lag2", "x"):
        PAPER[f"table9_col{_k}_{_term}"] = t9.PAPER_TABLE9[_k][_term]
        PAPER[f"table9_col{_k}_{_term}_t"] = t9.PAPER_TABLE9_TSTATS[_k][_term]
        PAPER[f"table9pub_col{_k}_{_term}"] = PUBLISHED["coef"][_k][_term]
        PAPER[f"table9pub_col{_k}_{_term}_t"] = PUBLISHED["tstat"][_k][_term]

# Predeclared tolerances. Enforced: the build fails if any is exceeded.
ACCEPTANCE = {
    "n_days": 0,
    "fig4a_q1_even_bps": 1.0,
    "fig4a_q1_odd_bps": 1.0,
    "total_even_log": 0.02,
    "lowest_quintile_even_log": 0.02,
    "other_even_log": 0.02,
    "n_other_even_days": 2,
    "reversal_share_paper": 0.02,
    "table7_decline1_days": 2,
    "table7_decline1_even_days": 2,
    "table7_decline2_days": 2,
    "table7_decline2_even_days": 2,
    "table7_decline3_days": 2,
    "table7_decline3_even_days": 2,
    "table9_n": 0,
}
# Reported only (FRED-vintage dependent): coefficient and t-statistic bands.
REPORTED_COEF_TOLERANCE = 0.05
REPORTED_TSTAT_TOLERANCE = 0.25


def output_names():
    """Every file the build publishes to ``_output/part_d/``."""
    names = []
    for s in FIGURE4_SAMPLES:
        for stem in ("figure4a", "figure4b"):
            names += [f"{stem}_{s}.{ext}" for ext in ("csv", "png", "pdf", "html")]
        names.append(f"reversal_decomposition_{s}.csv")
    for s in TABLE9_SAMPLES:
        names += [f"table9_{s}.{ext}" for ext in ("csv", "tex", "html")]
        names.append(f"table9_data_{s}.csv")
    names += [f"figure4a_regimes.{ext}" for ext in ("csv", "png", "pdf", "html")]
    names += [f"part_d_regimes.{ext}" for ext in ("csv", "tex", "html")]
    names += [f"table9_press_conference.{ext}" for ext in ("csv", "tex", "html")]
    names.append("table9_data_press_conference.csv")
    names += [f"table9_1994_2008_published.{ext}" for ext in ("csv", "tex", "html")]
    names += ["part_d_summary.tex", "part_d_paper_check.tex"]
    names += [
        "part_d_paper_check.csv",
        "part_d_sample_windows.csv",
        "part_d_target_changes.csv",
        "part_d_known_changes_check.csv",
    ]
    return names


def extended_labels(events, calendar, start=LABEL_START):
    """Part A's labels from ``start``, using Part A's own labelling function.

    Raises if the extension disagrees with the published calendar on any
    overlapping date, so Part D can never drift from the shared calendar.
    """
    from clean_fomc_calendar import build_cycle_calendar

    published_start = calendar["date"].min()
    start = min(pd.Timestamp(start), published_start)
    ext = build_cycle_calendar(events, start=start, end=calendar["date"].max())
    cols = ["cycle_day", "cycle_week", "is_market_holiday"]
    both = ext[["date", *cols]].merge(
        calendar[["date", *cols]], on="date", suffixes=("", "_published"), validate="one_to_one"
    )
    if len(both) != len(calendar):
        raise ValueError("Extended calendar does not cover the published calendar")
    for c in cols:
        a = both[c].astype("float64")
        b = both[f"{c}_published"].astype("float64")
        bad = ~((a == b) | (a.isna() & b.isna()))
        if bad.any():
            first = both.loc[bad, "date"].iloc[0]
            raise ValueError(f"Extended calendar differs from Part A's on {c}, e.g. {first:%Y-%m-%d}")
    return ext


def compare_with_paper(panel, target_aligned, scheduled):
    """This project's 1994-2016 values next to ``PAPER``, with tolerances."""
    s = rv.sample(panel, REPLICATION_START_DATE, REPLICATION_END_DATE)
    tbl, _ = rv.figure4_panel_a(s)
    q1 = tbl[tbl["quintile"] == 1].set_index("week_group")["mean"] * 1e4
    d = rv.reversal_decomposition(s)
    ours = {"n_days": int(d["n_days"]), "fig4a_q1_even_bps": q1["even"], "fig4a_q1_odd_bps": q1["odd"]}
    for key in (
        "total_even_log",
        "lowest_quintile_even_log",
        "other_even_log",
        "n_other_even_days",
        "reversal_share_paper",
    ):
        ours[key] = float(d[key])

    flagged = rv.add_decline_flags(panel, rv.decline_breakpoints(s))
    fs = rv.sample(flagged, REPLICATION_START_DATE, REPLICATION_END_DATE)
    fs = fs[fs["week_group"].notna()]
    for k in rv.DECLINE_DEFINITIONS:
        flag = fs[f"decline_{k}"]
        ours[f"table7_decline{k}_days"] = int(flag.sum())
        ours[f"table7_decline{k}_even_days"] = int((flag & fs["week_group"].eq("even")).sum())

    for prefix, version in (("table9", t9.PRIMARY_VERSION), ("table9pub", "published")):
        spec = t9.TABLE9_VERSIONS[version]
        frame = t9.build_table9_frame(
            flagged, target_aligned, scheduled, REPLICATION_START_DATE,
            TABLE9_REPLICATION_END, history=spec["history"],
        )
        for r in t9.run_table9(frame, hac_lags=spec["hac_lags"]):
            ours[f"{prefix}_n"] = r["nobs"]
            for term in ("y_lag1", "y_lag2", "x"):
                ours[f"{prefix}_col{r['column']}_{term}"] = r["coef"][term]
                ours[f"{prefix}_col{r['column']}_{term}_t"] = r["tstat"][term]

    out = pd.DataFrame({"paper": pd.Series(PAPER, dtype=float), "this_project": pd.Series(ours, dtype=float)})
    out.index.name = "quantity"
    out["difference"] = out["this_project"] - out["paper"]
    tol = pd.Series(ACCEPTANCE, dtype=float)
    out["enforced"] = out.index.isin(tol.index)
    reported = pd.Series(
        {
            k: REPORTED_TSTAT_TOLERANCE if k.endswith("_t") else REPORTED_COEF_TOLERANCE
            for k in out.index
            if k.startswith(("table9_col", "table9pub_col"))
        },
        dtype=float,
    )
    reported["table9pub_n"] = 0.0
    out["tolerance"] = tol.reindex(out.index).fillna(reported.reindex(out.index))
    out["within_tolerance"] = out["difference"].abs() <= out["tolerance"] + 1e-9
    return out


def check_acceptance(comparison):
    """Raise if any enforced quantity is missing or outside its tolerance."""
    enforced = comparison[comparison["enforced"]]
    failures = enforced[~enforced["within_tolerance"] | enforced["this_project"].isna()]
    if not failures.empty:
        lines = [
            f"{q}: paper {r.paper:g}, this project {r.this_project:g}, tolerance {r.tolerance:g}"
            for q, r in failures.iterrows()
        ]
        raise ValueError("Part D replication outside predeclared tolerance:\n" + "\n".join(lines))


def _plot_lines(ax, tbl, group_col, title):
    groups = list(tbl.groupby(group_col, observed=True, sort=True))
    spread = 0.03 * (tbl["mean_past_xret"].max() - tbl["mean_past_xret"].min()) * 100
    offsets = np.linspace(-spread / 2, spread / 2, len(groups)) if len(groups) > 1 else [0.0]
    for (name, g), dx in zip(groups, offsets):
        g = g.sort_values("quintile")
        err = [(g["mean"] - g["ci_low"]) * 1e4, (g["ci_high"] - g["mean"]) * 1e4]
        ax.errorbar(
            g["mean_past_xret"] * 100 + dx, g["mean"] * 1e4, yerr=err,
            marker="o", capsize=3, label=str(name),
        )
    ax.axhline(0, color="grey", linewidth=0.8)
    ax.set_xlabel("Avg. excess return, days t-5 to t-1, by quintile (%)")
    ax.set_ylabel("Avg. excess return on day t (bps)")
    ax.set_title(title, fontsize=10)
    ax.legend(fontsize=8)


# ---- Policy regimes for the update the course asks for ----------------------
# The zero lower bound is read from the target itself: weekdays on which the
# announcement-dated upper limit of the target range is 0.25% (2008-12-16 to
# 2015-12-15 and 2020-03-16 to 2022-03-15). The other two are dated by events.
ZLB_UPPER_LIMIT = 0.25
PRESS_CONFERENCE_START = "2011-04-27"  # the Chair's first post-meeting press conference
HIKING_CYCLE = ("2022-03-16", "2023-07-26")  # first and last hike of the 2022-2023 cycle
REGIMES = {
    "zlb": "Zero lower bound (target range 0-0.25%)",
    "press_conference": f"Press-conference era (from {PRESS_CONFERENCE_START})",
    "hiking_2022_2023": f"2022-2023 hiking cycle ({HIKING_CYCLE[0]} to {HIKING_CYCLE[1]})",
}
# Table IX is estimated for a regime only with enough meetings and target moves
# to identify four coefficients with Newey-West errors.
TABLE9_MIN_MEETINGS = 30
TABLE9_MIN_CHANGES = 5
# A regime starts in the middle of the meeting history, so its first meetings
# take their target changes and lags from the meetings just before it (the
# published table's rule) instead of being dropped (the working paper's rule,
# which only reflects where its 1994 data begin).
REGIME_TABLE9_HISTORY = True


# Sample descriptions used in figure and table captions on the ChartBook site.
SAMPLE_NOTES = {
    "1994_2016": "Replication of the published figure (1994-2016).",
    "1994_latest": "Update: the paper's procedure on 1994 to the latest data, "
    "with quintile cutoffs re-estimated on that sample.",
    "2017_latest": "Out-of-sample test: days after the paper's sample, sorted with the "
    "1994-2016 quintile cutoffs held fixed.",
    "1994_2008": "Replication of Table 9 in the working paper the course links (1994-2008).",
}


def html_page(title, body):
    """Standalone page in the same style as Part A's ChartBook exhibits."""
    import html

    return (
        '<!doctype html><html lang="en"><meta charset="utf-8">'
        f"<title>{html.escape(title)}</title>"
        "<style>body{max-width:1000px;margin:40px auto;padding:0 24px;font:17px/1.6 system-ui;"
        "color:#192d42}h1{font-size:25px}img{width:100%;height:auto}"
        "figcaption,p.note{color:#425569;border-top:1px solid #dce3e9;padding-top:16px}"
        "table{border-collapse:collapse;margin:16px 0}th,td{padding:4px 12px;text-align:right}"
        "th:first-child,td:first-child{text-align:left}thead th{border-bottom:1px solid #192d42}"
        "</style>"
        f"<h1>{html.escape(title)}</h1>{body}</html>"
    )


def figure_html(fig, title, caption):
    """Embed a Matplotlib figure as a PNG with its caption."""
    import base64
    import html
    from io import BytesIO

    png = BytesIO()
    fig.savefig(png, format="png", dpi=160, bbox_inches="tight")
    encoded = base64.b64encode(png.getvalue()).decode()
    body = (
        f'<figure><img alt="{html.escape(title)}" src="data:image/png;base64,{encoded}">'
        f"<figcaption>{html.escape(caption)}</figcaption></figure>"
    )
    return html_page(title, body)


def figure4_captions(tbl_a, sample_days, span, name):
    """Factual captions for Panels A and B from the plotted table."""
    q1 = tbl_a[tbl_a["quintile"] == 1].set_index("week_group")["mean"] * 1e4
    common = (
        f"{SAMPLE_NOTES[name]} {sample_days:,} weekdays from {span} are sorted into "
        "quintiles of the excess return over days t-5 to t-1, without conditioning on "
        "FOMC cycle time. Each point is a quintile's average day-t excess return against "
        "its average past-week return; bars are 95% normal-approximation confidence "
        "intervals. Days are on the weekday grid with holidays as zero-return days."
    )
    caption_a = (
        f"{common} After the lowest-quintile weeks, day-t returns average "
        f"{q1.get('even', float('nan')):.1f} bps on even-week days and "
        f"{q1.get('odd', float('nan')):.1f} bps on odd-week days."
    )
    caption_b = f"{common} Left: each even week (0, 2, 4, 6); right: each odd week (-1, 1, 3, 5)."
    return caption_a, caption_b


def plot_figure4(tbl_a, tbl_b, span, stem_a, stem_b, staging, captions=None):
    """Panel A (even vs odd) and Panel B (each even week; each odd week).

    Writes PNG and PDF files and, when ``captions`` is given, an HTML page per
    panel for the ChartBook site.
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7, 4.5))
    title_a = f"Figure 4A: even vs odd weeks, {span}"
    _plot_lines(ax, tbl_a, "week_group", title_a)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(staging / f"{stem_a}.{ext}", dpi=150)
    if captions is not None:
        (staging / f"{stem_a}.html").write_text(figure_html(fig, title_a, captions[0]))
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
    for ax, parity in zip(axes, ("even", "odd")):
        sub = tbl_b[tbl_b["parity"] == parity].copy()
        sub["group"] = sub["group"].cat.remove_unused_categories()
        _plot_lines(ax, sub, "group", f"Figure 4B: each {parity} week, {span}")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(staging / f"{stem_b}.{ext}", dpi=150)
    if captions is not None:
        title_b = f"Figure 4B: each FOMC cycle week, {span}"
        (staging / f"{stem_b}.html").write_text(figure_html(fig, title_b, captions[1]))
    plt.close(fig)


def regime_masks(days, target_upper):
    """Boolean Series over ``days`` for each regime in ``REGIMES``.

    The zero-lower-bound mask uses the announcement-dated upper limit of the
    target range. Days after the target's last observation are never
    classified as zero lower bound.
    """
    days = pd.DatetimeIndex(days)
    target_upper = target_upper.dropna().sort_index()
    if target_upper.empty:
        level = pd.Series(np.nan, index=days)
    else:
        target_upper.index = pd.DatetimeIndex(target_upper.index)
        level = target_upper.reindex(days, method="ffill")
        level[days > target_upper.index.max()] = np.nan
    return {
        "zlb": pd.Series((level <= ZLB_UPPER_LIMIT + 1e-9).to_numpy(), index=days),
        "press_conference": pd.Series(days >= pd.Timestamp(PRESS_CONFERENCE_START), index=days),
        "hiking_2022_2023": pd.Series(
            (days >= pd.Timestamp(HIKING_CYCLE[0])) & (days <= pd.Timestamp(HIKING_CYCLE[1])),
            index=days,
        ),
    }


def mask_periods(mask):
    """Contiguous runs of True in a daily mask, as "YYYY-MM-DD to YYYY-MM-DD"."""
    on = mask.astype(bool)
    starts = on & ~on.shift(1, fill_value=False)
    ends = on & ~on.shift(-1, fill_value=False)
    pairs = zip(on.index[starts.to_numpy()], on.index[ends.to_numpy()])
    return "; ".join(f"{a:%Y-%m-%d} to {b:%Y-%m-%d}" for a, b in pairs)


def regime_tables(panel, masks, week_bp, decline_bp, aligned, scheduled, last_day):
    """Figure 4A by regime, the regime summary, and Table IX where it can be estimated.

    All regimes sort with the fixed 1994-2016 cutoffs, so a "decline" means the
    same thing in every period.
    """
    flagged = rv.add_decline_flags(panel, decline_bp)
    changes = t9.meeting_target_changes(aligned, scheduled)
    figure_rows, summary_rows, table9 = [], [], None
    baseline = {"1994_2016": rv.sample(panel, REPLICATION_START_DATE, REPLICATION_END_DATE)}
    for name, days in {**baseline, **{k: panel[m.reindex(panel.index, fill_value=False)] for k, m in masks.items()}}.items():
        if rv.sortable_days(days).empty:
            continue
        tbl, _ = rv.figure4_panel_a(days, breakpoints=week_bp)
        figure_rows.append(tbl.assign(regime=name))
    for name, label in REGIMES.items():
        mask = masks[name].reindex(panel.index, fill_value=False)
        days = panel[mask]
        sortable = rv.sortable_days(days)
        q1 = sortable[rv.assign_quantile(sortable["past_xret"], week_bp).eq(1)]
        all_days, low = rv.even_minus_odd(sortable), rv.even_minus_odd(q1)
        in_regime = mask.reindex(changes.index, fill_value=False) if name == "zlb" else (
            pd.Series(changes.index >= pd.Timestamp(PRESS_CONFERENCE_START), index=changes.index)
            if name == "press_conference"
            else pd.Series(
                (changes.index >= pd.Timestamp(HIKING_CYCLE[0]))
                & (changes.index <= pd.Timestamp(HIKING_CYCLE[1])),
                index=changes.index,
            )
        )
        meetings = changes[in_regime.to_numpy() & changes["y"].notna().to_numpy()]
        moved = meetings[meetings["y"].abs() > 1e-9]
        estimable = len(meetings) >= TABLE9_MIN_MEETINGS and len(moved) >= TABLE9_MIN_CHANGES
        if name == "zlb":
            reason = (
                f"The target moved at only {len(moved)} of {len(meetings)} meetings, the moves "
                "into the zero lower bound; at every other meeting y = 0, so the regression "
                "has almost no variation to explain. Figure 4 still applies."
            )
        elif not estimable:
            reason = (
                f"Only {len(meetings)} meetings ({len(moved)} with a target change): too few "
                f"to estimate four coefficients with Newey-West errors ({t9.HAC_LAGS} lags)."
            )
        else:
            reason = f"Estimated: {len(meetings)} meetings, {len(moved)} with a target change."
        if estimable and name == "press_conference":
            frame = t9.build_table9_frame(
                flagged, aligned, scheduled, PRESS_CONFERENCE_START, last_day,
                history=REGIME_TABLE9_HISTORY,
            )
            table9 = (frame, t9.run_table9(frame))
        q1_means = q1.groupby("week_group")["xret"].mean() * 1e4
        summary_rows.append(
            {
                "regime": name,
                "description": label,
                "periods": mask_periods(mask),
                "weekdays": len(sortable),
                "lowest_quintile_days": len(q1),
                "q1_even_mean_bps": q1_means.get("even", np.nan),
                "q1_odd_mean_bps": q1_means.get("odd", np.nan),
                "q1_even_minus_odd_bps": low["diff_bps"],
                "q1_even_minus_odd_t": low["tstat"],
                "all_even_minus_odd_bps": all_days["diff_bps"],
                "all_even_minus_odd_t": all_days["tstat"],
                "meetings": len(meetings),
                "meetings_with_target_change": len(moved),
                "net_target_change_bps": float(meetings["y"].sum() * 100),
                "table9_estimated": bool(estimable and name == "press_conference"),
                "table9_note": reason,
            }
        )
    return pd.concat(figure_rows, ignore_index=True), pd.DataFrame(summary_rows), table9


def regimes_to_latex(summary):
    """Compact booktabs table of the regime summary."""
    lines = [
        r"\begin{tabular}{lrrrrrrr}",
        r"\toprule",
        r" & Weekdays & Q1 days & Q1 even & Q1 odd & Q1 even$-$odd & All even$-$odd & Meetings (moves) \\",
        r"\midrule",
    ]
    for _, r in summary.iterrows():
        lines.append(
            f"{r['description'].split(' (')[0]} & {r['weekdays']:,} & {r['lowest_quintile_days']:,} & "
            f"{r['q1_even_mean_bps']:.1f} & {r['q1_odd_mean_bps']:.1f} & "
            f"{r['q1_even_minus_odd_bps']:.1f} [{r['q1_even_minus_odd_t']:.2f}] & "
            f"{r['all_even_minus_odd_bps']:.1f} [{r['all_even_minus_odd_t']:.2f}] & "
            f"{r['meetings']} ({r['meetings_with_target_change']}) \\\\"
        )
    lines += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(lines) + "\n"


def regimes_to_html(summary):
    """HTML body for the regime summary page."""
    import html

    head = (
        "<tr><th>Regime</th><th>Periods</th><th>Weekdays</th><th>Q1 days</th>"
        "<th>Q1 even (bps)</th><th>Q1 odd (bps)</th><th>Q1 even&minus;odd [t]</th>"
        "<th>All even&minus;odd [t]</th><th>Meetings (moves)</th></tr>"
    )
    rows = []
    for _, r in summary.iterrows():
        rows.append(
            f"<tr><td>{html.escape(r['description'])}</td><td>{html.escape(r['periods'])}</td>"
            f"<td>{r['weekdays']:,}</td><td>{r['lowest_quintile_days']:,}</td>"
            f"<td>{r['q1_even_mean_bps']:.1f}</td><td>{r['q1_odd_mean_bps']:.1f}</td>"
            f"<td>{r['q1_even_minus_odd_bps']:.1f} [{r['q1_even_minus_odd_t']:.2f}]</td>"
            f"<td>{r['all_even_minus_odd_bps']:.1f} [{r['all_even_minus_odd_t']:.2f}]</td>"
            f"<td>{r['meetings']} ({r['meetings_with_target_change']})</td></tr>"
        )
    notes = "".join(
        f"<li><strong>{html.escape(r['description'])}:</strong> {html.escape(r['table9_note'])}</li>"
        for _, r in summary.iterrows()
    )
    return (
        f"<table><thead>{head}</thead><tbody>{''.join(rows)}</tbody></table>"
        '<p class="note">Day-t excess returns in basis points. Q1 days follow a past-week return '
        "in the lowest quintile, using the fixed 1994-2016 cutoffs so a decline means the same "
        "thing in every regime. Differences are even-week minus odd-week means with "
        "heteroskedasticity-robust t-statistics in brackets. Meetings counts scheduled meetings "
        "with an observed target, and moves those at which the target changed.</p>"
        f"<p><strong>Table IX by regime</strong></p><ul>{notes}</ul>"
    )


def plot_regimes(figure_rows, staging, caption):
    """Figure 4A for the 1994-2016 baseline and each regime, side by side."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    titles = {"1994_2016": "1994-2016 (paper's sample)", **{k: v.split(" (")[0] for k, v in REGIMES.items()}}
    names = [n for n in titles if n in set(figure_rows["regime"])]
    fig, axes = plt.subplots(1, len(names), figsize=(4.2 * len(names), 4.2))
    for ax, name in zip(np.atleast_1d(axes), names):
        _plot_lines(ax, figure_rows[figure_rows["regime"] == name], "week_group", titles[name])
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(staging / f"figure4a_regimes.{ext}", dpi=150)
    title = "Figure 4A by policy regime"
    (staging / "figure4a_regimes.html").write_text(figure_html(fig, title, caption))
    plt.close(fig)


CHECK_LABELS = {
    "n_days": "Weekdays, 1994-2016",
    "fig4a_q1_even_bps": "Figure 4A, lowest quintile, even weeks (bps)",
    "fig4a_q1_odd_bps": "Figure 4A, lowest quintile, odd weeks (bps)",
    "total_even_log": "Even-week log return, total",
    "lowest_quintile_even_log": "Even-week log return, lowest quintile",
    "other_even_log": "Even-week log return, other days",
    "reversal_share_paper": "Share of even-week return from reversals",
    "table7_decline1_days": "Decline days, definition 1",
    "table7_decline2_days": "Decline days, definition 2",
    "table7_decline3_days": "Decline days, definition 3",
    "table9_n": "Table 9 meetings (working paper)",
    "table9_col1_x": "Table 9 return-sum coefficient, column 1",
    "table9_col2_x": "Table 9 return-sum coefficient, column 2",
    "table9_col3_x": "Table 9 return-sum coefficient, column 3",
    "table9pub_n": "Table IX meetings (published)",
    "table9pub_col3_x": "Table IX return-sum coefficient, column 3",
}


def paper_check_to_latex(comparison):
    """Validation table for the report: the paper's numbers next to ours."""
    lines = [
        r"\begin{tabular}{lrrrl}",
        r"\toprule",
        r"Quantity & Paper & This project & Tolerance & Within \\",
        r"\midrule",
    ]
    for key, label in CHECK_LABELS.items():
        if key not in comparison.index:
            continue
        r = comparison.loc[key]
        integer = key.endswith("_n") or key.startswith(("n_", "table7"))
        fmt = (lambda v: f"{v:,.0f}") if integer else (lambda v: f"{v:.3f}")
        tol = "exact" if r["tolerance"] == 0 else f"{r['tolerance']:g}"
        kind = "" if r["enforced"] else " (reported)"
        mark = "yes" if r["within_tolerance"] else "no"
        lines.append(
            f"{label} & {fmt(r['paper'])} & {fmt(r['this_project'])} & {tol}{kind} & {mark} \\\\"
        )
    lines += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(lines) + "\n"


def _num(value, digits=1):
    """A number for LaTeX text (math mode keeps the minus sign right), or n/a."""
    return "n/a" if pd.isna(value) else f"${value:.{digits}f}$"


def _date(value):
    value = pd.Timestamp(value)
    return f"{value:%B} {value.day}, {value.year}"


def summary_macros(comparison, panel, week_bp, table9_results, summary, press_results):
    """\\newcommand macros for every Part D statistic quoted in the report."""
    def q1_diff(days):
        days = rv.sortable_days(days)
        return rv.even_minus_odd(days[rv.assign_quantile(days["past_xret"], week_bp).eq(1)])

    rep = q1_diff(rv.sample(panel, REPLICATION_START_DATE, REPLICATION_END_DATE))
    full_days = rv.sample(panel, REPLICATION_START_DATE, None)
    full = q1_diff(full_days)  # sorted with the 1994-2016 cutoffs, comparable to rep
    oos_days = rv.sample(panel, UPDATE_START, None)
    oos = q1_diff(oos_days)
    update = {r["column"]: r for r in table9_results.get("1994_latest", [])}
    press = {r["column"]: r for r in (press_results or [])}
    regimes = summary.set_index("regime")

    def significant_positive(d):
        return int(pd.notna(d["diff_bps"]) and d["diff_bps"] > 0 and d["tstat"] >= 1.96)

    values = {
        "PartDReplicationEvenBps": _num(comparison.loc["fig4a_q1_even_bps", "this_project"]),
        "PartDReplicationOddBps": _num(comparison.loc["fig4a_q1_odd_bps", "this_project"]),
        "PartDReplicationDiff": _num(rep["diff_bps"]),
        "PartDReplicationDiffT": _num(rep["tstat"], 2),
        "PartDOutOfSampleStart": _date(oos_days.index.min()),
        "PartDOutOfSampleEnd": _date(oos_days.index.max()),
        "PartDOutOfSampleDiff": _num(oos["diff_bps"]),
        "PartDOutOfSampleDiffT": _num(oos["tstat"], 2),
        "PartDOutOfSampleHeldUp": str(significant_positive(oos)),
        "PartDOutOfSampleReversed": str(int(pd.notna(oos["diff_bps"]) and oos["diff_bps"] < 0)),
        "PartDFullEnd": _date(full_days.index.max()),
        "PartDFullDiff": _num(full["diff_bps"]),
        "PartDFullDiffT": _num(full["tstat"], 2),
        "PartDFullSmaller": str(int(pd.notna(full["diff_bps"]) and full["diff_bps"] < rep["diff_bps"])),
        "PartDTableNineN": f"{comparison.loc['table9_n', 'this_project']:.0f}",
        "PartDTableNinePubN": f"{comparison.loc['table9pub_n', 'this_project']:.0f}",
    }
    for k, word in ((1, "One"), (2, "Two"), (3, "Three")):
        values[f"PartDTableNineCoef{word}"] = _num(comparison.loc[f"table9_col{k}_x", "this_project"], 3)
        values[f"PartDTableNinePaperCoef{word}"] = _num(comparison.loc[f"table9_col{k}_x", "paper"], 3)
    coefs = [comparison.loc[f"table9_col{k}_x", "this_project"] for k in (1, 2, 3)]
    values["PartDTableNineMonotone"] = str(int(all(c < 0 for c in coefs) and coefs[0] > coefs[1] > coefs[2]))
    values["PartDAllWithin"] = str(int(comparison["within_tolerance"].all()))
    values["PartDEnforcedWithin"] = str(int(comparison.loc[comparison["enforced"], "within_tolerance"].all()))
    values["PartDTableNinePubCoefThree"] = _num(comparison.loc["table9pub_col3_x", "this_project"], 3)
    values["PartDTableNinePubPaperCoefThree"] = _num(comparison.loc["table9pub_col3_x", "paper"], 3)
    words = {1: "One", 2: "Two", 3: "Three"}
    values["PartDUpdateEnd"] = _date(update[3]["last_meeting"]) if 3 in update else "n/a"
    significant = 0
    for k, word in words.items():
        coef = update[k]["coef"]["x"] if k in update else np.nan
        t = update[k]["tstat"]["x"] if k in update else np.nan
        values[f"PartDUpdateCoef{word}"], values[f"PartDUpdateT{word}"] = _num(coef, 3), _num(t, 2)
        significant += int(pd.notna(t) and coef < 0 and t <= -1.96)
    values["PartDUpdateSignificantCount"] = str(significant)
    for key, word in (("zlb", "Zlb"), ("press_conference", "Press"), ("hiking_2022_2023", "Hiking")):
        row = regimes.loc[key]
        d = {"diff_bps": row["q1_even_minus_odd_bps"], "tstat": row["q1_even_minus_odd_t"]}
        values[f"PartD{word}Diff"] = _num(d["diff_bps"])
        values[f"PartD{word}DiffT"] = _num(d["tstat"], 2)
        values[f"PartD{word}Significant"] = str(significant_positive(d))
        values[f"PartD{word}Meetings"] = f"{row['meetings']:.0f}"
        values[f"PartD{word}Moves"] = f"{row['meetings_with_target_change']:.0f}"
    values["PartDPressEstimated"] = str(int(3 in press))
    negative = 0
    for k, word in words.items():
        coef = press[k]["coef"]["x"] if k in press else np.nan
        t = press[k]["tstat"]["x"] if k in press else np.nan
        values[f"PartDPressCoef{word}"], values[f"PartDPressT{word}"] = _num(coef, 3), _num(t, 2)
        negative += int(pd.notna(coef) and coef < 0)
    values["PartDPressNegativeCount"] = str(negative)
    return "".join(f"\\newcommand{{\\{name}}}{{{value}}}\n" for name, value in values.items())


def build_outputs(factors, calendar, events, target_daily, output_dir, enforce=True):
    """Compute, check and publish every Part D output. Returns the comparison table."""
    from pull_fed_funds_target import (
        align_changes_to_announcements,
        check_known_changes,
    )

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    labels = extended_labels(events, calendar)
    panel = rv.prepare_daily_panel(factors.loc[HISTORY_START:], labels)
    panel = rv.add_lookback_returns(rv.add_window_returns(panel))
    last_day = min(panel.index.max(), pd.Timestamp(calendar["date"].max()))
    panel = panel.loc[:last_day]

    live = events[~events["is_cancelled"].astype(bool)]
    scheduled = events.loc[events["is_cycle_anchor"].astype(bool), "meeting_end"]
    scheduled = scheduled[scheduled <= last_day]
    aligned, changes = align_changes_to_announcements(
        target_daily[TARGET_COLUMN], live["meeting_end"], priority_dates=scheduled
    )
    aligned_mid, _ = align_changes_to_announcements(
        target_daily["target"], live["meeting_end"], priority_dates=scheduled
    )

    comparison = compare_with_paper(panel, aligned, scheduled)
    if enforce:
        check_acceptance(comparison)

    replication = rv.sample(panel, REPLICATION_START_DATE, REPLICATION_END_DATE)
    week_bp = rv.sorting_breakpoints(replication)
    decline_bp = rv.decline_breakpoints(replication)
    windows = []

    with TemporaryDirectory(dir=output_dir, prefix=".part-d-staging-") as tmp:
        staging = Path(tmp)
        comparison.to_csv(staging / "part_d_paper_check.csv")
        changes.to_csv(staging / "part_d_target_changes.csv", index=False)
        check_known_changes(aligned_mid).to_csv(staging / "part_d_known_changes_check.csv", index=False)

        for name, (start, end, bp_choice) in FIGURE4_SAMPLES.items():
            s = rv.sample(panel, start, end)
            bp = week_bp if bp_choice == "replication" else rv.sorting_breakpoints(s)
            tbl_a, _ = rv.figure4_panel_a(s, breakpoints=bp)
            tbl_b, _ = rv.figure4_panel_b(s, breakpoints=bp)
            decomp = rv.reversal_decomposition(s, breakpoints=bp)
            tbl_a.to_csv(staging / f"figure4a_{name}.csv", index=False)
            tbl_b.to_csv(staging / f"figure4b_{name}.csv", index=False)
            decomp.to_csv(staging / f"reversal_decomposition_{name}.csv", header=["value"])
            span = f"{s.index.min():%Y-%m-%d} to {s.index.max():%Y-%m-%d}"
            captions = figure4_captions(tbl_a, len(rv.sortable_days(s)), span, name)
            plot_figure4(
                tbl_a, tbl_b, span, f"figure4a_{name}", f"figure4b_{name}", staging, captions
            )
            windows.append(
                {
                    "output": "figure4",
                    "sample": name,
                    "first": s.index.min().date(),
                    "last": s.index.max().date(),
                    "days_used": len(rv.sortable_days(s)),
                    "breakpoints_from": bp_choice,
                }
            )

        table9_results = {}
        for name, (start, end, bp_choice) in TABLE9_SAMPLES.items():
            end = end or last_day
            bp = decline_bp if bp_choice == "replication" else rv.decline_breakpoints(rv.sample(panel, start, end))
            frame = t9.build_table9_frame(
                rv.add_decline_flags(panel, bp), aligned, scheduled, start, end,
                history=t9.TABLE9_VERSIONS[t9.PRIMARY_VERSION]["history"],
            )
            res = t9.run_table9(frame)
            table9_results[name] = res
            frame.to_csv(staging / f"table9_data_{name}.csv")
            t9.table9_to_frame(res, with_paper=name == "1994_2008").to_csv(
                staging / f"table9_{name}.csv", index=False
            )
            note = f"Newey-West t-statistics, {t9.HAC_LAGS} lags. Target: {TARGET_COLUMN}."
            (staging / f"table9_{name}.tex").write_text(t9.table9_to_latex(res, note))
            first, last = frame.index.min(), frame.index.max()
            html_note = (
                f"{SAMPLE_NOTES.get(name, '')} One observation per scheduled FOMC meeting, "
                f"{first:%Y-%m-%d} to {last:%Y-%m-%d}; the dependent variable is the change "
                "in the fed funds target since the previous meeting (percentage points). "
                f"t-statistics in brackets are Newey-West with {t9.HAC_LAGS} lags. "
                "The target is the FRED series, using the upper limit of the target "
                "range after 2008."
            )
            (staging / f"table9_{name}.html").write_text(
                html_page(f"Table 9: predicting target changes, {name.replace('_', '-')}",
                          t9.table9_to_html(res, html_note))
            )
            windows.append(
                {
                    "output": "table9",
                    "sample": name,
                    "first": frame.index.min().date(),
                    "last": frame.index.max().date(),
                    "meetings": len(frame),
                    "meetings_with_target": int(frame["target_after"].notna().sum()),
                    "target_observed_through": aligned.last_valid_index().date(),
                    "regression_n": res[0]["nobs"] if res else 0,
                    "breakpoints_from": bp_choice,
                }
            )

        masks = regime_masks(panel.index, aligned)
        figure_rows, summary, regime_table9 = regime_tables(
            panel, masks, week_bp, decline_bp, aligned, scheduled, last_day
        )
        figure_rows.to_csv(staging / "figure4a_regimes.csv", index=False)
        summary.to_csv(staging / "part_d_regimes.csv", index=False)
        (staging / "part_d_regimes.tex").write_text(regimes_to_latex(summary))
        (staging / "part_d_regimes.html").write_text(
            html_page("Part D by policy regime", regimes_to_html(summary))
        )
        plot_regimes(
            figure_rows,
            staging,
            "Figure 4A for the paper's 1994-2016 sample and for each policy regime the course "
            "asks about, all sorted with the fixed 1994-2016 quintile cutoffs. Each point is a "
            "quintile's average day-t excess return on even- or odd-week days against its "
            "average past-week return; bars are 95% normal-approximation confidence intervals. "
            "The zero-lower-bound panel pools 2008-2015 and 2020-2022. Vertical scales "
            "differ across panels.",
        )
        if regime_table9 is not None:
            frame, res = regime_table9
        else:  # not estimable with the available data: publish the meeting data only
            frame = t9.build_table9_frame(
                rv.add_decline_flags(panel, decline_bp), aligned, scheduled,
                PRESS_CONFERENCE_START, last_day, history=REGIME_TABLE9_HISTORY,
            )
            res = []
        frame.to_csv(staging / "table9_data_press_conference.csv")
        t9.table9_to_frame(res).to_csv(staging / "table9_press_conference.csv", index=False)
        note = f"Newey-West t-statistics, {t9.HAC_LAGS} lags. Target: {TARGET_COLUMN}."
        (staging / "table9_press_conference.tex").write_text(t9.table9_to_latex(res, note))
        press_note = (
            f"Press-conference era: scheduled meetings from {PRESS_CONFERENCE_START} with an "
            "observed target, sorted with the fixed 1994-2016 decline cutoffs. Includes the "
            "zero-lower-bound meetings (y = 0) and the 2015-2019, 2022-2023 and later "
            f"hiking and cutting cycles. t-statistics are Newey-West with {t9.HAC_LAGS} lags."
        )
        body = t9.table9_to_html(res, press_note) if res else f'<p class="note">{press_note} Not estimated: too few meetings with an observed target.</p>'
        (staging / "table9_press_conference.html").write_text(
            html_page("Table IX in the press-conference era", body)
        )

        pub = t9.TABLE9_VERSIONS["published"]
        pub_frame = t9.build_table9_frame(
            rv.add_decline_flags(panel, decline_bp), aligned, scheduled,
            REPLICATION_START_DATE, TABLE9_REPLICATION_END, history=pub["history"],
        )
        pub_res = t9.run_table9(pub_frame, hac_lags=pub["hac_lags"])
        t9.table9_to_frame(pub_res, with_paper=True, version="published").to_csv(
            staging / "table9_1994_2008_published.csv", index=False
        )
        (staging / "table9_1994_2008_published.tex").write_text(
            t9.table9_to_latex(pub_res, f"Newey-West t-statistics, {pub['hac_lags']} lags.")
        )
        pub_note = (
            "The published version's Table IX: all 120 scheduled meetings of 1994-2008, the "
            "first ones taking their changes and lags from late 1993, with Newey-West "
            f"t-statistics ({pub['hac_lags']} lags) as in its table note. The working-paper "
            "table, which the course links, is the primary replication."
        )
        (staging / "table9_1994_2008_published.html").write_text(
            html_page("Table IX as published (1994-2008)", t9.table9_to_html(pub_res, pub_note))
        )
        (staging / "part_d_paper_check.tex").write_text(paper_check_to_latex(comparison))
        (staging / "part_d_summary.tex").write_text(
            summary_macros(comparison, panel, week_bp, table9_results, summary,
                           regime_table9[1] if regime_table9 is not None else None)
        )

        pd.DataFrame(windows).to_csv(staging / "part_d_sample_windows.csv", index=False)
        publish_staged_files(staging, output_dir, output_names())
    return comparison


def read_inputs(data_dir):
    """Read Part A's calendar files and the target as one consistent snapshot.

    Part A's publisher holds ``clean/.publish.lock`` while it replaces files,
    so reading all three under the same lock means a concurrent refresh can
    never pair one generation of the daily calendar with another of the
    meeting events.
    """
    from filelock import FileLock

    clean = Path(data_dir) / "clean"
    with FileLock(str(clean / ".publish.lock")):
        calendar = pd.read_parquet(clean / "fomc_calendar_daily.parquet")
        events = pd.read_parquet(clean / "fomc_meetings.parquet")
        target = pd.read_parquet(clean / "fed_funds_target.parquet").set_index("date")
    return calendar, events, target


def main(argv=None):
    from clean_fama_french import read_daily_factors

    data = config("DATA_DIR")
    parser = ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--factors", type=Path, default=data / "raw/F-F_Research_Data_Factors_daily.csv")
    args, _ = parser.parse_known_args(argv)

    calendar, events, target = read_inputs(data)
    comparison = build_outputs(
        factors=read_daily_factors(args.factors),
        calendar=calendar,
        events=events,
        target_daily=target,
        output_dir=config("OUTPUT_DIR") / "part_d",
    )
    outside = comparison[~comparison["within_tolerance"]]
    print(f"Part D outputs written to {config('OUTPUT_DIR') / 'part_d'}")
    if not outside.empty:
        print("Reported quantities outside their tolerance (not enforced):")
        print(outside[["paper", "this_project", "tolerance"]].to_string())


if __name__ == "__main__":
    main()
