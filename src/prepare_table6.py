"""Align Board meetings and daily returns to the shared Table 6 weekday grid."""

import argparse

import pandas as pd

from atomic_io import publish_calendar_frames
from clean_fama_french import read_daily_factors
from prepare_table2 import author_input_path, read_author_stata
from settings import FIGURE1_UPDATE_END_DATE, REPLICATION_END_DATE, REPLICATION_START_DATE, config


PUBLIC_START = "2001-05-21"
CANCELLED_NOTICE = "https://www.federalreserve.gov/aboutthefed/boardmeetings/201510.htm"


def read_author_data(path):
    """Extract the original weekday sample and implement Stata's gross-return rule."""
    frame = read_author_stata(path, ["year", "month", "day", "dr", "mktrf", "rf"])
    frame["date"] = pd.to_datetime(frame[["year", "month", "day"]])
    frame["board_meeting"] = frame["dr"].eq(1)
    market = (1 + (frame["mktrf"] + frame["rf"]) / 100).fillna(1)
    bill = (1 + frame["rf"] / 100).fillna(1)
    frame["excess_return_pct"] = 100 * (market - bill)
    return frame.set_index("date", verify_integrity=True).sort_index().loc[REPLICATION_START_DATE:REPLICATION_END_DATE, ["board_meeting", "excess_return_pct"]]


def previous_board_meeting(weekdays, meetings):
    """Flag a Board meeting in the previous five rows of the weekday grid."""
    expected = pd.bdate_range(weekdays[0], weekdays[-1])
    if not weekdays.equals(expected):
        raise ValueError("The Board lookback requires a continuous weekday calendar")
    flags = pd.Series(weekdays.isin(meetings), index=weekdays)
    return flags.shift(1, fill_value=False).rolling(5, min_periods=1).max().astype(bool)


def meeting_reconciliation(official, authors):
    """Audit every distinct meeting date in the overlap with the authors' sample."""
    fed = official.loc[official["date"].between(PUBLIC_START, REPLICATION_END_DATE)].copy()
    legacy = authors.loc[PUBLIC_START:REPLICATION_END_DATE, "board_meeting"]
    reference = pd.DataFrame({"date": legacy.index[legacy]})
    audit = fed.merge(reference, on="date", how="outer", validate="one_to_one", indicator=True)
    audit["status"] = audit.pop("_merge").map({"both": "matched", "left_only": "federal_reserve_only", "right_only": "author_only"}).astype(str)
    audit["notes"] = ""
    official_only = audit["status"].eq("federal_reserve_only")
    audit.loc[official_only, "notes"] = "Standalone weekday record in the cited minutes with no author flag."
    author_only = audit["status"].eq("author_only")
    audit.loc[author_only, "notes"] = "No eligible dated entry in the public minutes."
    cancelled = author_only & audit["date"].eq("2015-10-05")
    audit.loc[cancelled, ["source", "notes"]] = [CANCELLED_NOTICE, "Board meeting notice marked cancelled."]
    return audit.sort_values("date", ignore_index=True)


def regression_panel(calendar, returns, meetings):
    """Construct the lookback before restricting to the paper's cycle days."""
    panel = calendar.assign(excess_return_pct=returns)
    if panel["excess_return_pct"].isna().any():
        raise ValueError("Daily returns do not cover the selected Table 6 weekdays")
    panel["after_board_meeting"] = previous_board_meeting(panel.index, meetings)
    return panel.loc[panel["in_paper_window"], ["cycle_week", "excess_return_pct", "after_board_meeting"]].reset_index()


def prepare_table6(version):
    """Write the paper inputs or the public-data update and its date audit."""
    clean = config("DATA_DIR") / "clean"
    calendar = pd.read_parquet(clean / "fomc_calendar_daily.parquet").set_index("date", verify_integrity=True)
    calendar = calendar.loc[REPLICATION_START_DATE:]
    authors = read_author_data(author_input_path())
    author_meetings = authors.index[authors["board_meeting"]]
    original = calendar.loc[:REPLICATION_END_DATE]
    if version == "replication":
        panel = regression_panel(original, authors["excess_return_pct"], author_meetings)
        publish_calendar_frames({"table6_replication": panel}, clean)
        return

    official = pd.read_parquet(clean / "board_meetings_fed.parquet")
    if official.empty or official["date"].min() != pd.Timestamp(PUBLIC_START):
        raise ValueError("Official Board minutes must start at May 21, 2001")
    factors = read_daily_factors(config("DATA_DIR") / "raw/F-F_Research_Data_Factors_daily.csv")
    end = min(factors.index.max(), official["date"].max(), calendar.index.max(),
              pd.Timestamp(FIGURE1_UPDATE_END_DATE))
    if end <= pd.Timestamp(REPLICATION_END_DATE):
        raise ValueError("Table 6 update inputs must cover dates after the original sample")
    calendar = calendar.loc[:end]
    market = (100 * factors["market_excess"]).reindex(calendar.index)
    market = market.mask(calendar["is_market_holiday"], 0.0)
    before_public = author_meetings[author_meetings < PUBLIC_START]
    reconstructed = before_public.union(pd.DatetimeIndex(official["date"]))
    update = regression_panel(calendar, market, reconstructed)
    comparison = regression_panel(original, market, author_meetings)
    audit = meeting_reconciliation(official, authors)
    publish_calendar_frames({"table6_update": update, "table6_author_dates": comparison, "table6_board_audit": audit}, clean)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", choices=["replication", "update"])
    prepare_table6(parser.parse_args().version)
