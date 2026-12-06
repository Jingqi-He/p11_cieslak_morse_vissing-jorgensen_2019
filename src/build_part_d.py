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

# Reported in the published paper (Journal of Finance, 2019) for 1994-2016;
# Table IX for 1994-2008. (The 2018 working-paper draft prints 280 even-week
# days for decline definition 2 in Table 7; the published table corrects it
# to 297.)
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
for _k in (1, 2, 3):
    for _term in ("y_lag1", "y_lag2", "x"):
        PAPER[f"table9_col{_k}_{_term}"] = t9.PAPER_TABLE9[_k][_term]
        PAPER[f"table9_col{_k}_{_term}_t"] = t9.PAPER_TABLE9_TSTATS[_k][_term]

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
            names += [f"{stem}_{s}.{ext}" for ext in ("csv", "png", "pdf")]
        names.append(f"reversal_decomposition_{s}.csv")
    for s in TABLE9_SAMPLES:
        names += [f"table9_{s}.csv", f"table9_{s}.tex", f"table9_data_{s}.csv"]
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

    frame = t9.build_table9_frame(
        flagged, target_aligned, scheduled, REPLICATION_START_DATE, TABLE9_REPLICATION_END
    )
    for r in t9.run_table9(frame):
        ours["table9_n"] = r["nobs"]
        for term in ("y_lag1", "y_lag2", "x"):
            ours[f"table9_col{r['column']}_{term}"] = r["coef"][term]
            ours[f"table9_col{r['column']}_{term}_t"] = r["tstat"][term]

    out = pd.DataFrame({"paper": pd.Series(PAPER, dtype=float), "this_project": pd.Series(ours, dtype=float)})
    out.index.name = "quantity"
    out["difference"] = out["this_project"] - out["paper"]
    tol = pd.Series(ACCEPTANCE, dtype=float)
    out["enforced"] = out.index.isin(tol.index)
    reported = pd.Series(
        {
            k: REPORTED_TSTAT_TOLERANCE if k.endswith("_t") else REPORTED_COEF_TOLERANCE
            for k in out.index
            if k.startswith("table9_col")
        },
        dtype=float,
    )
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


def plot_figure4(tbl_a, tbl_b, span, stem_a, stem_b, staging):
    """Panel A (even vs odd) and Panel B (each even week; each odd week)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7, 4.5))
    _plot_lines(ax, tbl_a, "week_group", f"Figure 4A: even vs odd weeks, {span}")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(staging / f"{stem_a}.{ext}", dpi=150)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
    for ax, parity in zip(axes, ("even", "odd")):
        sub = tbl_b[tbl_b["parity"] == parity].copy()
        sub["group"] = sub["group"].cat.remove_unused_categories()
        _plot_lines(ax, sub, "group", f"Figure 4B: each {parity} week, {span}")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(staging / f"{stem_b}.{ext}", dpi=150)
    plt.close(fig)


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
            plot_figure4(tbl_a, tbl_b, span, f"figure4a_{name}", f"figure4b_{name}", staging)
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

        for name, (start, end, bp_choice) in TABLE9_SAMPLES.items():
            end = end or last_day
            bp = decline_bp if bp_choice == "replication" else rv.decline_breakpoints(rv.sample(panel, start, end))
            frame = t9.build_table9_frame(rv.add_decline_flags(panel, bp), aligned, scheduled, start, end)
            res = t9.run_table9(frame)
            frame.to_csv(staging / f"table9_data_{name}.csv")
            t9.table9_to_frame(res, with_paper=name == "1994_2008").to_csv(
                staging / f"table9_{name}.csv", index=False
            )
            note = f"Newey-West t-statistics, {t9.HAC_LAGS} lags. Target: {TARGET_COLUMN}."
            (staging / f"table9_{name}.tex").write_text(t9.table9_to_latex(res, note))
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
