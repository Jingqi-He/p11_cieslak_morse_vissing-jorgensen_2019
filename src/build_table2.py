"""Fit the Table 2 regressions and write the published-format results."""

import argparse

import numpy as np
import pandas as pd
from statsmodels.regression.linear_model import OLS

from atomic_io import atomic_write_bytes
from prepare_table2 import MARKETS, NEXT_RETURN_COLUMNS
from settings import REPLICATION_END_DATE, config

ROWS = {
    "week_0": "Week 0",
    "weeks_2_4_6": "Weeks 2, 4, and 6",
    "week_2": "Week 2",
    "week_4": "Week 4",
    "week_6": "Week 6",
    "const": "Constant",
}
MODELS = (["week_0", "weeks_2_4_6", "const"], ["week_0", "week_2", "week_4", "week_6", "const"])
COUNT_WORDS = ("none", "one", "two", "three", "four")
PAPER_TABLE = (
    (("0.141***", "3.37"), ("0.087***", "2.93"), ("-0.033*", "-1.81")),
    (("0.141***", "3.37"), ("0.076**", "2.08"), ("0.083**", "1.96"),
     ("0.210**", "2.52"), ("-0.033*", "-1.81")),
    (("0.186***", "4.09"), ("0.169***", "5.05"), ("-0.067***", "-3.22")),
    (("0.186***", "4.09"), ("0.187***", "4.44"), ("0.140***", "2.99"),
     ("0.237***", "2.94"), ("-0.067***", "-3.22")),
)


def fit_table2(frame):
    """Fit both dummy specifications for each market with HC1 inference."""
    latest = frame.loc[frame[list(NEXT_RETURN_COLUMNS.values())].notna().all(axis=1), "date"].max()
    sample = frame.loc[frame["in_paper_window"] & frame["date"].le(latest)].copy()
    week = sample["cycle_week"]
    for number in (0, 2, 4, 6):
        sample[f"week_{number}"] = week.eq(number).astype(float)
    sample["weeks_2_4_6"] = week.isin((2, 4, 6)).astype(float)
    sample["const"] = 1.0

    rows = []
    for market_index, (market, next_return) in enumerate(NEXT_RETURN_COLUMNS.items()):
        data = sample.dropna(subset=[next_return])
        for model_index, columns in enumerate(MODELS):
            design = data[columns]
            if len(data) <= len(columns) or np.linalg.matrix_rank(design) != len(columns):
                raise ValueError(f"Insufficient Table 2 observations for {market} and {columns}")
            model = OLS(data[next_return], design).fit(cov_type="HC1", use_t=True)
            column = 1 + 2 * market_index + model_index
            for term in columns:
                p = model.pvalues[term]
                rows.append({"column": column, "market": market, "term": term,
                    "coefficient": model.params[term],
                    "robust_t": model.tvalues[term],
                    "p_value": p,
                    "stars": "*" * sum(p < threshold for threshold in (0.01, 0.05, 0.10)),
                    "observations": int(model.nobs),
                    "first_date": data["date"].min().date(),
                    "last_date": data["date"].max().date()})
    return pd.DataFrame(rows)


def check_replication(results):
    """Compare every published value at the precision of the printed table."""
    differences = []
    for column, expected in enumerate(PAPER_TABLE, start=1):
        rows = results.loc[results["column"].eq(column)]
        displayed = tuple(
            (f"{row.coefficient:.3f}{row.stars}", f"{row.robust_t:.2f}")
            for row in rows.itertuples(index=False)
        )
        if displayed != expected:
            differences.append(f"Column {column}: got {displayed}, expected {expected}")
        if not len(rows) or not rows["observations"].eq(5996).all():
            differences.append(f"Column {column}: expected 5,996 observations")
    if differences:
        raise ValueError("Table 2 replication differs from the paper:\n" + "\n".join(differences))


def table_grid(results):
    """Build shared display rows for the report and HTML tables."""
    indexed = results.set_index(["term", "column"])
    rows = []
    for term, label in ROWS.items():
        coef, stats = [label], [""]
        for column in range(1, 5):
            if (term, column) in indexed.index:
                row = indexed.loc[(term, column), :]
                coef.append(f"{row.coefficient:.3f}{row.stars}")
                stats.append(f"({row.robust_t:.2f})")
            else:
                coef.append("")
                stats.append("")
        rows.extend((coef, stats))
    counts = results.groupby("column")["observations"].first()
    rows.append(["Observations", *[f"{count:,}" for count in counts]])
    return rows


def pooled_effects(results):
    """Select the week 0 and pooled even-week estimates for both markets."""
    pooled = results["column"].isin((1, 3)) & results["term"].isin(("week_0", "weeks_2_4_6"))
    return results.loc[pooled].set_index(["market", "term"])


def positive_at_five_percent(effects):
    """Count positive effects that are significant at the 5% level."""
    return int((effects["coefficient"].gt(0) & effects["p_value"].lt(0.05)).sum())


def effect_count_subject(count, noun):
    """Format a subject and verb for a count out of four effects."""
    if count == 4:
        return f"all four{noun} are"
    verb = "is" if count == 1 else "are"
    return f"{COUNT_WORDS[count]} of the four{noun} {verb}"


def ftse_report_macros(original_results, results, later_results):
    """Format the FTSE sample comparisons quoted in the report."""
    original = pooled_effects(original_results)
    later = pooled_effects(later_results)
    full = pooled_effects(results)
    developed_week_zero = ("developed_ex_us", "week_0")
    emerging_week_zero = ("emerging", "week_0")
    later_developed = later.loc[developed_week_zero, :]
    insignificant_others = int(later.drop(developed_week_zero)["p_value"].ge(0.05).sum())
    if insignificant_others == 3:
        other_subject = "The other three estimates are"
    else:
        verb = "is" if insignificant_others == 1 else "are"
        other_subject = f"{COUNT_WORDS[insignificant_others].capitalize()} of the other three estimates {verb}"
    smaller = int(full["coefficient"].lt(original["coefficient"]).sum())

    values = {
        "TableTwoFTSEEndMonth": f"{results['last_date'].max():%B %Y}",
        "TableTwoFTSEOriginalYears": f"{original['first_date'].min().year}--{original['last_date'].max().year}",
        "TableTwoFTSELateStartYear": str(later["first_date"].min().year),
        "TableTwoFTSEFullPositive": effect_count_subject(positive_at_five_percent(full), " effects"),
        "TableTwoFTSEFullSmaller": effect_count_subject(smaller, ""),
        "TableTwoFTSEOriginalDeveloped": f"{100 * original.loc[developed_week_zero, 'coefficient']:.1f}",
        "TableTwoFTSEFullDeveloped": f"{100 * full.loc[developed_week_zero, 'coefficient']:.1f}",
        "TableTwoFTSEOriginalEmerging": f"{100 * original.loc[emerging_week_zero, 'coefficient']:.1f}",
        "TableTwoFTSEFullEmerging": f"{100 * full.loc[emerging_week_zero, 'coefficient']:.1f}",
        "TableTwoFTSELateNegative": effect_count_subject(int(later["coefficient"].lt(0).sum()), " estimates").capitalize(),
        "TableTwoFTSELateDeveloped": f"{100 * later_developed['coefficient']:.1f}",
        "TableTwoFTSELateDevelopedSignificance": "significant" if later_developed["p_value"] < 0.05 else "insignificant",
        "TableTwoFTSELateOtherInsignificant": other_subject,
    }
    return [rf"\newcommand{{\{name}}}{{{value}}}" for name, value in values.items()]


def write_exhibit(results, source, report_macros=()):
    """Publish the fitted estimates in machine-readable, LaTeX and HTML formats."""
    output = config("OUTPUT_DIR")
    stem = f"table2_{source}"
    first = results["first_date"].min()
    last = results["last_date"].max()
    dates = f"{first:%B} {first.day}, {first.year} to {last:%B} {last.day}, {last.year}"
    details = ("Returns are measured in percentage points. Robust t-statistics are in parentheses. "
               "One, two, and three stars indicate significance at the 10%, 5%, and 1% levels.")
    if source == "msci":
        title = "Table 2 Replication"
        source_label = "Original MSCI USD returns from the authors' replication package"
        note = (f"This table uses the same MSCI data as the paper. The regression sample runs from {dates}. "
                "The coefficients, robust t-statistics, significance stars, and observation counts match "
                "the published Table 2 shown in the paper. All four estimates are positive and significant "
                f"at the 5% level. {details}")
    else:
        source_label = "FTSE Developed ex US and FTSE Emerging USD price-index returns from WRDS Datastream"
        effects = pooled_effects(results)
        if source == "ftse_later":
            title = "Post-2016 Regression Table"
            negative = effects["coefficient"].lt(0)
            subject = effect_count_subject(int(negative.sum()), " even-week estimates in columns (1) and (3)")
            significant = int((negative & effects["p_value"].lt(0.05)).sum())
            significant_subject = effect_count_subject(significant, " estimates").capitalize()
            finding = f"{subject.capitalize()} negative. {significant_subject} significantly negative at the 5% level."
        else:
            title = "Up-to-Date Regression Table"
            subject = effect_count_subject(positive_at_five_percent(effects), " estimates").capitalize()
            finding = f"{subject} positive and significant at the 5% level."
        note = f"This table uses FTSE data from WRDS. The regression sample runs from {dates}. {finding} {details}"
    rows = table_grid(results)
    latex = [rf"\subsection*{{{title}}}", rf"\textit{{{source_label}}}\par",
             r"\begin{table}[H]", r"\centering\footnotesize", r"\begin{tabular}{lrrrr}", r"\toprule",
             r" & \multicolumn{2}{c}{Developed ex US} & \multicolumn{2}{c}{Emerging markets} \\",
             r" & (1) & (2) & (3) & (4) \\", r"\midrule"]
    latex.extend(" & ".join(row) + r" \\" for row in rows)
    latex_note = note.replace("%", r"\%")
    latex.extend([r"\bottomrule", r"\end{tabular}",
                  rf"\caption*{{{latex_note}}}", r"\end{table}"])
    latex.extend(report_macros)
    header = ['Term', 'Developed ex US (1)', 'Developed ex US (2)', 'Emerging markets (3)', 'Emerging markets (4)']
    html_table = pd.DataFrame(rows, columns=header).to_html(index=False, border=0)
    html = (f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{title}</title>'
            f'<body><h2>{title}</h2><p><em>{source_label}</em></p>{html_table}<p>{note}</p></body></html>')
    atomic_write_bytes(output / f"{stem}.tex", ("\n".join(latex) + "\n").encode())
    atomic_write_bytes(output / f"{stem}.html", html.encode())
    atomic_write_bytes(output / f"{stem}.csv", results.to_csv(index=False, lineterminator="\n").encode())


def source_comparison(msci, ftse):
    """Compare same-day returns in the original sample and count FTSE gaps."""
    overlap = msci.merge(ftse, on="date", suffixes=("_msci", "_ftse"), validate="one_to_one")
    rows = []
    for market in MARKETS:
        a = overlap[f"{market}_msci"]
        b = overlap[f"{market}_ftse"]
        rows.append({"market": market, "common_dates": int((a.notna() & b.notna()).sum()),
            "correlation": a.corr(b),
            "mean_absolute_difference_bp": (a - b).abs().mean() * 100,
            "missing_ftse_quotes": int(overlap[f"{market}_missing_quote"].sum()),
            "ftse_returns_after_quote_gap": int(overlap[f"{market}_after_gap"].sum())})
    return pd.DataFrame(rows)


def matched_source_regressions(msci, ftse):
    """Fit each source and their paired return difference on identical dates."""
    returns = list(NEXT_RETURN_COLUMNS.values())
    msci = msci.dropna(subset=returns).set_index("date", drop=False, verify_integrity=True)
    ftse = ftse.dropna(subset=returns).set_index("date", drop=False, verify_integrity=True)
    dates = msci.index.intersection(ftse.index)
    msci, ftse = msci.loc[dates], ftse.loc[dates]
    calendar_columns = ["cycle_week", "in_paper_window"]
    if not msci[calendar_columns].equals(ftse[calendar_columns]):
        raise ValueError("The matched Table 2 inputs have different FOMC labels")
    difference = msci.copy()
    difference[returns] = ftse[returns] - msci[returns]
    return pd.concat([
        fit_table2(frame).assign(source=source)
        for source, frame in (("MSCI", msci), ("FTSE", ftse), ("FTSE minus MSCI", difference))
    ], ignore_index=True)


def source_report_macros(comparison, estimates):
    """Supply report numbers while keeping the explanation editable in LaTeX."""
    correlations = comparison.set_index("market")["correlation"]
    effects = estimates.loc[estimates["term"].ne("const")]
    differences = effects.loc[effects["source"].eq("FTSE minus MSCI")]
    pooled_differences = differences.loc[differences["column"].isin((1, 3))]
    pooled_estimates = effects.loc[effects["column"].isin((1, 3)) & effects["source"].isin(("MSCI", "FTSE"))]
    positive_significant = pooled_estimates["coefficient"].gt(0) & pooled_estimates["p_value"].lt(0.01)
    both = positive_significant.groupby([pooled_estimates["market"], pooled_estimates["term"]]).all()
    values = {
        "TableTwoDevelopedCorrelation": f"{correlations['developed_ex_us']:.3f}",
        "TableTwoEmergingCorrelation": f"{correlations['emerging']:.3f}",
        "TableTwoMatchedCount": f"{estimates['observations'].min():,}",
        "TableTwoSignificantInBoth": str(int(both.sum())),
        "TableTwoLargestPooledGap": f"{100 * pooled_differences['coefficient'].abs().max():.2f}",
        "TableTwoSmallestDifferenceP": f"{differences['p_value'].min():.3f}",
    }
    return "\n".join(rf"\newcommand{{\{name}}}{{{value}}}" for name, value in values.items()) + "\n"


def build_table2(source):
    """Generate a checked replication, the FTSE update or the source comparison."""
    clean = config("DATA_DIR") / "clean"
    if source == "compare":
        msci = pd.read_parquet(clean / "table2_msci.parquet")
        ftse = pd.read_parquet(clean / "table2_ftse.parquet")
        comparison = source_comparison(msci, ftse)
        estimates = matched_source_regressions(msci, ftse)
        output = config("OUTPUT_DIR")
        for name, frame in (("table2_source_comparison", comparison), ("table2_matched_source_regressions", estimates)):
            atomic_write_bytes(output / f"{name}.csv", frame.to_csv(index=False, lineterminator="\n").encode())
        atomic_write_bytes(output / "table2_source_comparison.tex", source_report_macros(comparison, estimates).encode())
        return

    frame = pd.read_parquet(clean / f"table2_{source}.parquet")
    results = fit_table2(frame)
    if source == "msci":
        check_replication(results)
        print("Table 2 MSCI matches all published coefficients, t-statistics, stars and counts.")
        write_exhibit(results, source)
        return

    original_period = frame["date"].le(pd.Timestamp(REPLICATION_END_DATE))
    original_results = fit_table2(frame.loc[original_period])
    later_results = fit_table2(frame.loc[~original_period])
    write_exhibit(results, source, ftse_report_macros(original_results, results, later_results))
    write_exhibit(later_results, "ftse_later")

    flags = [f"{market}_{flag}" for market in MARKETS for flag in ("missing_quote", "after_gap")]
    gaps = frame.loc[frame[flags].eq(True).any(axis=1), ["date", *flags]]
    output = config("OUTPUT_DIR") / "table2_ftse_quote_gaps.csv"
    atomic_write_bytes(output, gaps.to_csv(index=False, lineterminator="\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=("msci", "ftse", "compare"))
    build_table2(parser.parse_args().source)
