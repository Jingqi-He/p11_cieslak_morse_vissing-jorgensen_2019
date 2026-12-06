"""Prepare each Table 2 input on the shared FOMC weekday calendar."""

import argparse
import hashlib
import io
import json
import zipfile

import numpy as np
import pandas as pd

from atomic_io import atomic_write_bytes
from pull_table2_wrds import FTSE_TICKERS, ftse_cache_path
from settings import REPLICATION_END_DATE, REPLICATION_START_DATE, config

MSCI_COLUMNS = {"ret_DMxUS": "developed_ex_us", "ret_EM": "emerging"}
MARKETS = list(MSCI_COLUMNS.values())
NEXT_RETURN_COLUMNS = {market: f"{market}_t_plus_1" for market in MARKETS}
CALENDAR_COLUMNS = ["date", "cycle_week", "in_paper_window"]


def author_input_path():
    """Use the official archive or its extracted Stata input."""
    authors = config("DATA_DIR") / "raw/authors"
    archive = authors / "replication.zip"
    extracted = authors / "fomc_data_base.dta"
    return extracted if extracted.is_file() and not archive.is_file() else archive


def read_author_stata(source, columns):
    """Read selected columns from the verified archive member or extracted file."""
    provenance = json.loads((config("MANUAL_DATA_DIR") / "author_reference_provenance.json").read_text())
    if source.suffix == ".zip":
        with zipfile.ZipFile(source) as archive:
            data = archive.read(provenance["input_member"])
    else:
        data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != provenance["input_sha256"]:
        raise ValueError(f"Author data does not match the recorded Stata input: {source}")
    return pd.read_stata(io.BytesIO(data), columns=columns, convert_categoricals=False)


def load_author_returns(source):
    """Read the authors' USD simple returns, already in percentage points."""
    frame = read_author_stata(source, ["year", "month", "day", *MSCI_COLUMNS])
    frame["date"] = pd.to_datetime(frame[["year", "month", "day"]])
    return frame.rename(columns=MSCI_COLUMNS)[["date", *MARKETS]]


def ftse_returns_from_levels(levels):
    """Compute one-weekday returns and keep gaps visible in the result."""
    if set(levels["dsindexmnem"]) != set(FTSE_TICKERS.values()):
        raise ValueError("Expected the two Table 2 FTSE tickers")
    if set(levels["isocurrcode"]) != {"USD"}:
        raise ValueError("Table 2 FTSE price levels must be in USD")
    if levels["valuedate"].dt.dayofweek.ge(5).any():
        raise ValueError("FTSE price dates must be weekdays")
    if levels["pi_"].dropna().le(0).any() or np.isinf(levels["pi_"]).any():
        raise ValueError("FTSE price levels must be positive and finite")
    prices = levels.pivot(index="valuedate", columns="dsindexmnem", values="pi_")
    prices = prices.rename(columns={ticker: market for market, ticker in FTSE_TICKERS.items()})
    dates = pd.bdate_range(prices.index.min(), prices.index.max(), name="date")
    prices = prices.reindex(dates)[MARKETS]
    # Keep unreported weekdays missing, including returns that would span those gaps.
    returns = prices.pct_change(fill_method=None) * 100
    for market in MARKETS:
        returns[f"{market}_missing_quote"] = prices[market].isna()
        returns[f"{market}_after_gap"] = prices[market].notna() & prices[market].shift().isna()
    return returns.reset_index()


def align_returns(calendar, returns):
    """Align the next weekday's return to today's FOMC label."""
    calendar = calendar.sort_values("date")
    dates = pd.bdate_range(calendar["date"].iloc[0], calendar["date"].iloc[-1], name="date")
    if not pd.DatetimeIndex(calendar["date"]).equals(dates):
        raise ValueError("Table 2 needs one calendar row per weekday")

    grid = dates.append(pd.DatetimeIndex([dates[-1] + pd.offsets.BDay()]))
    aligned = returns.set_index("date").reindex(grid)
    # Shift on the full calendar before filtering out days outside the paper's window.
    next_returns = aligned[MARKETS].shift(-1).rename(columns=NEXT_RETURN_COLUMNS)
    return calendar.join(aligned.join(next_returns), on="date", validate="one_to_one")


def prepare_table2(source):
    """Write the specified analysis frame and keep the two data paths independent."""
    data = config("DATA_DIR")
    calendar = pd.read_parquet(data / "clean/fomc_calendar_daily.parquet", columns=CALENDAR_COLUMNS)
    if source == "msci":
        returns = load_author_returns(author_input_path())
        calendar = calendar.loc[calendar["date"].between(REPLICATION_START_DATE, REPLICATION_END_DATE)]
    else:
        levels = pd.read_parquet(ftse_cache_path())
        returns = ftse_returns_from_levels(levels)

    frame = align_returns(calendar, returns)
    atomic_write_bytes(data / f"clean/table2_{source}.parquet", frame.to_parquet(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=("msci", "ftse"))
    prepare_table2(parser.parse_args().source)
