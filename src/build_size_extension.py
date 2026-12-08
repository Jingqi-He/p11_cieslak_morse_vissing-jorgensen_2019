"""Compare FOMC-cycle return spreads across U.S. size deciles."""

from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
import statsmodels.formula.api as smf

from atomic_io import publish_staged_files, published_files
from clean_fama_french import read_daily_factors
from settings import (
    FIGURE1_UPDATE_END_DATE,
    REPLICATION_END_DATE,
    REPLICATION_START_DATE,
    config,
)

SIZE_FILENAME = "Portfolios_Formed_on_ME_daily.csv"
HAC_LAGS = 5


def read_size_returns(path):
    """Read only the value-weighted smallest and largest daily deciles."""
    text = path.read_text(encoding="utf-8-sig")
    section = text.split("Average Value Weighted Returns -- Daily", 1)[1]
    section = section.split("Average Equal Weighted Returns -- Daily", 1)[0]
    frame = pd.read_csv(StringIO(section), index_col=0)
    dates = frame.index.astype(str).str.strip()
    frame = frame.loc[dates.str.fullmatch(r"\d{8}"), ["Lo 10", "Hi 10"]].copy()
    frame.index = pd.to_datetime(frame.index.astype(str).str.strip(), format="%Y%m%d")
    if not frame.index.is_unique or frame.empty:
        raise ValueError("Expected nonempty size returns with unique dates")
    frame.columns = ["small", "large"]
    return frame.apply(pd.to_numeric).replace([-99.99, -999], float("nan")) / 100


def estimate_spreads(panel):
    """Report raw and beta-adjusted spreads with HAC confidence intervals."""
    rows = []
    periods = {
        "1994-2016": panel.loc[REPLICATION_START_DATE:REPLICATION_END_DATE],
        "2017 onward": panel.loc["2017-01-01":FIGURE1_UPDATE_END_DATE],
    }
    for period, sample in periods.items():
        for spec, data in (
            ("Include week 0", sample),
            ("Exclude week 0", sample.loc[sample["cycle_week"].ne(0)]),
        ):
            means = data.groupby("even")[["small", "large", "spread"]].mean() * 10000
            if set(means.index) != {0, 1}:
                raise ValueError(f"Both odd and even weeks are required: {period}, {spec}")
            fit = smf.ols("spread ~ even * market_excess", data=data).fit(
                cov_type="HAC", cov_kwds={"maxlags": HAC_LAGS}
            )
            lower, upper = fit.conf_int().loc["even"] * 10000
            row = {
                "Sample": period, "Specification": spec,
                "Through": data.index.max().date().isoformat(), "N": int(fit.nobs),
            }
            for label in ("small", "large"):
                row[f"{label.title()} odd"] = means.loc[0, label]
                row[f"{label.title()} even"] = means.loc[1, label]
            row.update({
                "Raw spread": means.loc[1, "spread"] - means.loc[0, "spread"],
                "Adjusted spread": fit.params["even"] * 10000,
                "95% lower": lower, "95% upper": upper,
            })
            rows.append(row)
    return pd.DataFrame(rows)


def build_panel(sizes, factors, calendar):
    """Align on shared weekdays and fill only confirmed market closures."""
    calendar = calendar.set_index("date", verify_integrity=True).sort_index()
    end = min(sizes.index.max(), factors.index.max(), pd.Timestamp(FIGURE1_UPDATE_END_DATE))
    panel = calendar.loc[REPLICATION_START_DATE:end].join(sizes).join(factors)
    returns = ["small", "large", "risk_free", "market_excess"]
    holidays = panel["is_market_holiday"]
    missing = ~holidays & panel[returns].isna().any(axis=1)
    if missing.any():
        first = panel.index[missing][0].date()
        raise ValueError(f"Missing size or factor returns on {missing.sum()} trading day(s); first: {first}")
    panel.loc[holidays, returns] = 0.0
    panel = panel.loc[panel["in_paper_window"]].copy()
    panel[["small", "large"]] = panel[["small", "large"]].sub(panel["risk_free"], axis=0)
    panel["spread"] = panel["small"] - panel["large"]
    panel["even"] = panel["is_even_week"].astype(int)
    return panel


def intervals_cover_zero(results):
    """Identify confidence intervals that contain or touch zero."""
    return results["95% lower"].le(0) & results["95% upper"].ge(0)


def render_report_summary(results):
    """Generate the report's size findings from the same estimates as the table."""
    gaps = results.pivot(index="Sample", columns="Specification", values="Adjusted spread")
    with_week_zero = " and ".join(
        f"${gap:.2f}$ ({sample.replace('-', '--')})"
        for sample, gap in gaps["Include week 0"].items()
    )
    without_week_zero = " and ".join(f"${gap:.2f}$" for gap in gaps["Exclude week 0"])
    intervals = results.dropna(subset=["95% lower", "95% upper"])
    count = int(intervals_cover_zero(intervals).sum())
    if count == len(results):
        finding = (rf"All {count} 95\% confidence intervals include zero, so the evidence "
                   r"for a size difference is inconclusive at the 5\% level.")
    elif intervals.empty:
        finding = r"The 95\% confidence intervals are unavailable."
    else:
        finding = rf"{count} of the {len(intervals)} available 95\% confidence intervals include zero."
    text = (
        "With week 0 included, the beta-adjusted small-minus-large gaps are "
        f"{with_week_zero} basis points per weekday. Excluding week 0, "
        f"the corresponding gaps are {without_week_zero}. {finding}"
    )
    return rf"\newcommand{{\SizeExtensionFindings}}{{{text}}}" + "\n"


def render_site_table(results):
    """Split the site exhibit into compact descriptive and regression tables."""
    labels = ["Sample", "Specification"]
    groups = ["Small odd", "Small even", "Large odd", "Large even", "Raw spread"]
    descriptive = results[[*labels, *groups]].rename(columns={"Raw spread": "Raw gap"})
    regression = results[[*labels, "Through", "N", "Adjusted spread"]].copy()
    regression["95% CI"] = [
        f"[{lower:.2f}, {upper:.2f}]"
        for lower, upper in zip(results["95% lower"], results["95% upper"])
    ]
    regression = regression.rename(columns={"Adjusted spread": "Adjusted gap"})
    count = int(intervals_cover_zero(results).sum())
    conclusion = f"The 95% interval includes zero in {count} of {len(results)} specifications."
    return (
        '<!doctype html><html lang="en"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>Size extension</title><style>'
        'body{font:14px/1.4 system-ui,sans-serif;margin:0.6rem;color:#17212b}'
        'h2{font-size:1rem;margin:.7rem 0 .35rem}p{margin:.35rem 0}'
        'table{border-collapse:collapse;width:100%;table-layout:fixed}'
        'th,td{padding:.25rem .3rem;text-align:right;overflow-wrap:anywhere;'
        'border-bottom:1px solid #cbd5e1}th{background:#edf2f7}'
        'th:nth-child(-n+2),td:nth-child(-n+2){text-align:left}'
        '</style><body><h2>Descriptive results</h2>'
        '<p>Average excess returns and gaps in basis points per weekday.</p>'
        + descriptive.to_html(index=False, border=0, float_format="%.2f")
        + '<h2>Beta-adjusted regression</h2>'
        + f'<p>{conclusion} Intervals use Newey–West with {HAC_LAGS} lags.</p>'
        + regression.to_html(index=False, border=0, float_format="%.2f")
        + '</body></html>'
    )


def main():
    """Join the shared calendar and publish the CSV and report tables."""
    data = config("DATA_DIR")
    output = config("OUTPUT_DIR")
    factors = read_daily_factors(data / "raw/F-F_Research_Data_Factors_daily.csv")
    sizes = read_size_returns(data / "raw" / SIZE_FILENAME)
    with published_files(data / "clean"):
        calendar = pd.read_parquet(data / "clean/fomc_calendar_daily.parquet")
    results = estimate_spreads(build_panel(sizes, factors, calendar))
    exports = {
        "size_extension.csv": results.to_csv(index=False),
        "size_extension.html": render_site_table(results),
        "size_extension.tex": results.to_latex(index=False, escape=True, float_format="%.2f"),
        "size_extension_summary.tex": render_report_summary(results),
    }
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output, prefix=".size-extension-") as temporary:
        staging = Path(temporary)
        for name, content in exports.items():
            (staging / name).write_bytes(content.encode("utf-8"))
        publish_staged_files(staging, output, list(exports))


if __name__ == "__main__":
    main()
