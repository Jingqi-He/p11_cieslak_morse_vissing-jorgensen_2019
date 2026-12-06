"""Estimate Table 6 and export the regression and Board date checks."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
from filelock import FileLock
from statsmodels.api import OLS, add_constant

from atomic_io import publish_staged_files, published_files
from settings import REPLICATION_END_DATE, config


EVEN_WEEKS = (0, 2, 4, 6)
POST_MEETING_TERMS = [f"week_{week}_after" for week in EVEN_WEEKS]
ROWS = {**{f"week_{week}_after": f"Week {week} after a Board meeting" for week in EVEN_WEEKS},
    "even_without": "Even week without a recent meeting",
    "odd_after": "Odd week after a Board meeting",
    "const": "Odd week without a recent meeting (constant)"}
PAPER_N = 5997
# Table 6 prints coefficients to three decimals and t-statistics to two.
PAPER_COEFFICIENTS = (0.179, 0.187, 0.166, 0.166, 0.040, 0.032, -0.038)
PAPER_T = (3.69, 3.31, 2.63, 1.48, 0.81, 0.81, -1.41)
COEFFICIENT_TOLERANCE = 0.0005
T_TOLERANCE = 0.005
TABLE_NOTE = ("Coefficients are in percentage points per day. Robust t-statistics are in parentheses. "
              "One, two, and three stars indicate significance at the 10%, 5%, and 1% levels.")


def fit_table6(panel):
    """Estimate all six interactions with Stata-style HC1 t inference."""
    week, after = panel["cycle_week"], panel["after_board_meeting"]
    even = week.isin(EVEN_WEEKS)
    groups = pd.DataFrame({**{f"week_{k}_after": week.eq(k) & after for k in EVEN_WEEKS},
        "even_without": even & ~after,
        "odd_after": ~even & after}).astype(float)
    baseline = groups.sum(axis=1).eq(0)
    if not groups.sum().gt(0).all() or not baseline.any():
        raise ValueError("Table 6 requires observations in all seven regression groups")
    result = OLS(panel["excess_return_pct"], add_constant(groups)).fit(cov_type="HC1", use_t=True)
    return pd.DataFrame({
        "coefficient": result.params, "std_error_hc1": result.bse,
        "t_stat": result.tvalues, "p_value": result.pvalues,
        "group_observations": pd.concat([groups.sum().astype(int), pd.Series({"const": int(baseline.sum())})]), "n_obs": int(result.nobs)}).reindex(ROWS).rename_axis("term")


def check_replication(estimates):
    """Check the published sample size, coefficients and t values."""
    expected = pd.DataFrame({"coefficient": PAPER_COEFFICIENTS, "t_stat": PAPER_T}, index=ROWS)
    tolerances = pd.Series({"coefficient": COEFFICIENT_TOLERANCE, "t_stat": T_TOLERANCE})
    differences = (estimates[expected.columns].reindex(expected.index) - expected).abs()
    failed = differences.index[~differences.le(tolerances + 1e-12).all(axis=1)].tolist()
    if failed or not estimates["n_obs"].eq(PAPER_N).all():
        raise ValueError(f"Table 6 replication failed. N={estimates['n_obs'].iloc[0]}; terms={failed}")


def significance_stars(p_value):
    """Assign stars using the thresholds stated in the table note."""
    return "*" * sum(p_value < cutoff for cutoff in (0.10, 0.05, 0.01))


def display_results(results):
    """Format the coefficient and robust t-statistic for each display cell."""
    table = {}
    for name, estimates in results.items():
        cells = []
        for result in estimates.itertuples():
            stars = significance_stars(result.p_value)
            cells.append(f"{result.coefficient:.3f}{stars} ({result.t_stat:.2f})")
        table[name] = cells + [f"{estimates['n_obs'].iloc[0]:,}"]
    return pd.DataFrame(table, index=[*ROWS.values(), "Observations"])


def write_exhibit(stem, results, title, caption, output):
    """Write machine-readable estimates and report-ready HTML and LaTeX."""
    table = display_results(results)
    csv = pd.concat(results, names=["sample"]).to_csv()
    note = f"{caption} {TABLE_NOTE}"
    html = table.to_html().replace("<thead>", f"<caption><strong>{title}</strong><br>{note}</caption>\n<thead>", 1)
    latex = table.to_latex(escape=True)
    latex_note = note.replace("%", r"\%")
    latex = "\n".join([rf"\subsection*{{{title}}}", r"\begin{table}[H]", r"\centering", r"\small",
        latex.rstrip(), rf"\caption*{{{latex_note}}}", r"\end{table}", ""])
    for extension, data in {"csv": csv, "html": html, "tex": latex}.items():
        (output / f"{stem}.{extension}").write_bytes(data.encode())


def significant_weeks(estimates, cutoff):
    """Return the post-meeting even weeks significant at the given level."""
    return tuple(week for week, term in zip(EVEN_WEEKS, POST_MEETING_TERMS)
                 if estimates.at[term, "p_value"] < cutoff)


def week_label(weeks):
    """Format one or more cycle weeks for the report."""
    labels = [str(week) for week in weeks]
    if len(labels) == 1:
        return f"week {labels[0]}"
    joiner = ", and " if len(labels) > 2 else " and "
    return f"weeks {', '.join(labels[:-1])}{joiner}{labels[-1]}"


def significance_sentence(at_one, at_five, before=()):
    """Describe each significant week at its tightest reported level."""
    clauses = []
    for level, weeks in ((1, at_one), (5, tuple(week for week in at_five if week not in at_one))):
        if not weeks:
            continue
        verb = "is" if len(weeks) == 1 else "are"
        if level == 1 and set(weeks).issubset(before):
            verb = "remains" if len(weeks) == 1 else "remain"
        clauses.append(rf"{week_label(weeks)} {verb} significant at the {level}\% level")
    if not clauses:
        return r"None of the four post-meeting even-week estimates are significant at the 5\% level."
    return ", and ".join(clauses).capitalize() + "."


def write_report_summary(audit, comparison, full_sample, out_of_sample, end, output):
    """Supply computed counts and comparisons to the editable report text."""
    counts = audit["status"].value_counts()
    author = comparison["Author dates"].loc[POST_MEETING_TERMS]
    original = comparison["Reconstructed dates"].loc[POST_MEETING_TERMS]
    change = 100 * author["coefficient"].sub(original["coefficient"]).abs().max()
    common = tuple(week for week, term in zip(EVEN_WEEKS, POST_MEETING_TERMS)
                   if all(table.at[term, "coefficient"] > 0 and table.at[term, "p_value"] < 0.05
                          for table in (author, original)))
    original_one = significant_weeks(original, 0.01)
    original_five = significant_weeks(original, 0.05)
    full_one = significant_weeks(full_sample, 0.01)
    full_five = significant_weeks(full_sample, 0.05)
    late_five = significant_weeks(out_of_sample, 0.05)
    example_terms = POST_MEETING_TERMS[:3]
    earlier_examples = original.loc[example_terms]
    values = {
        "TableSixMatchedDates": f"{counts.get('matched', 0):,}",
        "TableSixPublicOnlyDates": f"{counts.get('federal_reserve_only', 0):,}",
        "TableSixAuthorOnlyDates": f"{counts.get('author_only', 0):,}",
        "TableSixMaxDifference": f"{change:.2f}",
        "TableSixCommonSignificantCount": str(len(common)),
        "TableSixCommonSignificantWeeks": week_label(common) if common else "",
        "TableSixUpdateEndMonth": f"{pd.Timestamp(end):%B %Y}",
        "TableSixOriginalSignificance": significance_sentence(original_one, original_five),
        "TableSixFullSignificance": significance_sentence(full_one, full_five, original_one),
        "TableSixLateSignificantCount": str(len(late_five)),
        "TableSixLateSignificantWeeks": week_label(late_five) if late_five else "",
        "TableSixPatternDisappears": str(int(earlier_examples["coefficient"].gt(0).all()
                                            and set(EVEN_WEEKS[:3]).issubset(original_five)
                                            and not late_five)),
        "TableSixLateWeekSixEstimate": f"${100 * out_of_sample.loc['week_6_after', 'coefficient']:.1f}$",
        "TableSixLateWeekSixCount": f"{out_of_sample.loc['week_6_after', 'group_observations']:,}",
    }
    for label, estimates in (("Original", original), ("Full", full_sample), ("Late", out_of_sample)):
        effects = estimates.loc[example_terms, "coefficient"]
        first, second, third = [f"${100 * value:.1f}$" for value in effects]
        values[f"TableSix{label}Examples"] = f"{first}, {second}, and {third}"
        if label != "Original":
            prior = original if label == "Full" else full_sample
            values[f"TableSix{label}ExampleVerb"] = "fall to" if effects.lt(prior.loc[example_terms, "coefficient"]).all() else "are"
    text = "\n".join(rf"\newcommand{{\{name}}}{{{value}}}" for name, value in values.items()) + "\n"
    (output / "table6_summary.tex").write_bytes(text.encode())


def build_update(clean, output):
    """Calculate the same-sample date comparison and all update periods."""
    with published_files(clean):
        updated = pd.read_parquet(clean / "table6_update.parquet")
        author_dates = pd.read_parquet(clean / "table6_author_dates.parquet")
        audit = pd.read_parquet(clean / "table6_board_audit.parquet")
    original = updated["date"].le(REPLICATION_END_DATE)
    end = updated["date"].max().strftime("%Y-%m-%d")
    update = {"1994-2016": fit_table6(updated.loc[original]),
        f"1994 to {end}": fit_table6(updated),
        f"2017 to {end}": fit_table6(updated.loc[~original])}
    write_exhibit("table6_update", update, "Table 6 Update and Post-2016 Results",
                  f"This table uses reconstructed Board dates and Fama-French returns through {end}.", output)
    comparison = {"Author dates": fit_table6(author_dates), "Reconstructed dates": update["1994-2016"]}
    write_exhibit("table6_date_comparison", comparison, "Table 6 Board Meeting Date Comparison",
                  "Both columns use the same 1994-2016 Fama-French returns and FOMC calendar. "
                  "The Board dates come from the authors' data in the first column and from the reconstruction in the second.", output)
    write_report_summary(audit, comparison, update[f"1994 to {end}"], update[f"2017 to {end}"], end, output)


def build_table6(version):
    """Build the selected exhibits before replacing any previous outputs."""
    clean, output = config("DATA_DIR") / "clean", config("OUTPUT_DIR")
    output.mkdir(parents=True, exist_ok=True)
    with (FileLock(str(output / ".table6-build.lock")),
          TemporaryDirectory(dir=output, prefix=".table6-stage-") as temporary):
        staging = Path(temporary)
        if version == "replication":
            with published_files(clean):
                panel = pd.read_parquet(clean / "table6_replication.parquet")
            estimates = fit_table6(panel)
            check_replication(estimates)
            caption = "This table uses the authors' original Board dates and returns from 1994 to 2016."
            week_four_p = estimates.at["week_4_after", "p_value"]
            if significance_stars(week_four_p) == "***":
                caption += (f" Our two-sided robust p-value for week 4 is {week_four_p:.4f}. "
                            "It is below the 1% cutoff, so our table reports three stars. "
                            "The paper reports two stars for the same coefficient.")
            write_exhibit("table6_replication", {"1994-2016": estimates},
                          "Table 6 Replication", caption, staging)
        else:
            build_update(clean, staging)
        publish_staged_files(staging, output, sorted(path.name for path in staging.iterdir()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", choices=["replication", "update"])
    build_table6(parser.parse_args().version)
