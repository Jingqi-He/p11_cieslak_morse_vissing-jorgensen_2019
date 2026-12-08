"""Compare FOMC-cycle return spreads across U.S. size deciles."""

from io import StringIO

import pandas as pd
import statsmodels.formula.api as smf

from atomic_io import atomic_write_bytes
from clean_fama_french import read_daily_factors
from settings import END_DATE, REPLICATION_END_DATE, REPLICATION_START_DATE, config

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
        "2017 onward": panel.loc["2017-01-01":END_DATE],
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


def main():
    """Join the shared calendar and publish the CSV and report tables."""
    data = config("DATA_DIR")
    output = config("OUTPUT_DIR")
    factors = read_daily_factors(data / "raw/F-F_Research_Data_Factors_daily.csv")
    sizes = read_size_returns(data / "raw" / SIZE_FILENAME)
    calendar = pd.read_parquet(data / "clean/fomc_calendar_daily.parquet")
    calendar = calendar.set_index("date", verify_integrity=True)
    panel = sizes.join(factors, how="inner").join(calendar[["cycle_week"]], how="inner")
    panel = panel.dropna().sort_index()
    panel = panel.loc[panel["cycle_week"].isin(range(-1, 7))].copy()
    panel[["small", "large"]] = panel[["small", "large"]].sub(panel["risk_free"], axis=0)
    panel["spread"] = panel["small"] - panel["large"]
    panel["even"] = panel["cycle_week"].isin([0, 2, 4, 6]).astype(int)
    results = estimate_spreads(panel)
    exports = {
        "csv": results.to_csv(index=False),
        "html": results.to_html(index=False, float_format="%.2f"),
        "tex": results.to_latex(index=False, escape=True, float_format="%.2f"),
    }
    for ext, content in exports.items():
        atomic_write_bytes(output / f"size_extension.{ext}", content.encode("utf-8"))


if __name__ == "__main__":
    main()
