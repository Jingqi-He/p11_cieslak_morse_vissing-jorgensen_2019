"""Verify Board-date parsing, the Table 6 lookback and regression outputs."""

import subprocess
import sys
from math import sqrt
from pathlib import Path

import pandas as pd
import pytest

import prepare_table6 as prep
import pull_board_meetings as board
from atomic_io import published_files
from build_table6 import check_replication, fit_table6, significance_stars, write_report_summary
from prepare_table6 import (
    author_input_path, meeting_reconciliation, previous_board_meeting,
    read_author_data, regression_panel,
)
from pull_board_meetings import meeting_headings, minutes_links, standalone_meetings
from settings import REPLICATION_END_DATE, REPLICATION_START_DATE, config


def test_minutes_link_and_date_headings():
    base = "https://www.federalreserve.gov/monetarypolicy/discountrate-archive.htm"
    html = '''<a href="/newsevents/press/monetary/bcreg20070904b1.pdf ">July 9 through August 6, 2007 (PDF)</a>
              <a href="http://www.federalreserve.gov/other.pdf">Insecure (PDF)</a>
              <a href="https://example.org/other.pdf">Unrelated (PDF)</a>'''
    assert list(minutes_links(html, base)) == [
        "https://www.federalreserve.gov/newsevents/pressreleases/files/monetary20070904a1.pdf"
    ]
    text = """DISCOUNT AND ADVANCE RATES
    July 9, 2007.
    Several Reserve Bank directors voted on July 5, 2007.
    Effective July 10, 2007.
    Background: Office of the Secretary memorandum, July 6, 2007.
    Implementation: Federal Register document,
    July 12, 2007.
    August\xa06,\xa02007.
    """
    assert list(meeting_headings(text)) == list(pd.to_datetime(["2007-07-09", "2007-08-06"]))


@pytest.mark.parametrize("refresh", [False, True])
def test_minutes_refresh_applies_to_indexes_and_pdfs(tmp_path, monkeypatch, refresh):
    calls = []

    def download(url, path, refresh=False):
        calls.append((path.suffix, refresh))
        if path.suffix == ".html":
            path.write_text('<a href="/minutes.pdf">Board minutes (PDF)</a>')

    monkeypatch.setattr(board, "download", download)
    assert len(board.download_minutes(tmp_path, refresh)) == 1
    assert calls == [(".html", refresh), (".html", refresh), (".pdf", refresh)]


def test_interrupted_publication_recovers_previous_batch(tmp_path):
    staging = tmp_path / "stage"
    staging.mkdir()
    (tmp_path / "table.csv").write_text("old csv")
    (tmp_path / "table.tex").write_text("old tex")
    for name in ("table.csv", "table.html", "table.tex"):
        (staging / name).write_text("new version")
    script = """
import os
from pathlib import Path
import sys

sys.path.insert(0, sys.argv[1])
from atomic_io import publish_staged_files

replace = Path.replace
def interrupt_after_html(self, target):
    result = replace(self, target)
    if target.name == "table.html":
        os._exit(42)
    return result

Path.replace = interrupt_after_html
directory = Path(sys.argv[2])
publish_staged_files(directory / "stage", directory, ["table.csv", "table.html", "table.tex"])
"""
    src = Path(__file__).resolve().parents[1] / "src"
    result = subprocess.run([sys.executable, "-c", script, str(src), str(tmp_path)], timeout=20)
    assert result.returncode == 42
    assert (tmp_path / "table.csv").read_text() == "new version"
    with published_files(tmp_path):
        assert (tmp_path / "table.csv").read_text() == "old csv"
        assert (tmp_path / "table.tex").read_text() == "old tex"
        assert not (tmp_path / "table.html").exists()
    assert not (tmp_path / ".publish-recovery").exists()


def test_lookback_includes_lag_five_and_excludes_same_day():
    weekdays = pd.bdate_range("2024-01-12", "2024-01-23")
    assert previous_board_meeting(weekdays, [weekdays[0]]).tolist() == [False, True, True, True, True, True, False, False]
    sunday = pd.Timestamp("2024-01-14")
    assert not previous_board_meeting(weekdays, [sunday]).any()


def test_replication_keeps_meeting_history_outside_return_sample(monkeypatch):
    dates = pd.bdate_range("1993-12-24", "1994-01-05", name="date")
    source = pd.DataFrame({"year": dates.year, "month": dates.month, "day": dates.day,
                           "dr": dates.isin(pd.to_datetime(["1993-12-24", "1993-12-27"])),
                           "mktrf": 0.2, "rf": 0.01})
    monkeypatch.setattr(prep, "read_author_stata", lambda *_: source)
    authors = read_author_data(None)
    sample = dates[dates >= REPLICATION_START_DATE]
    calendar = pd.DataFrame({"cycle_week": 1, "in_paper_window": True}, index=sample)
    meetings = authors.index[authors["board_meeting"]]
    assert meetings.tolist() == [pd.Timestamp("1993-12-27")]
    panel = regression_panel(calendar, authors["excess_return_pct"], meetings)
    assert panel["date"].tolist() == list(sample)
    assert panel["after_board_meeting"].tolist() == [True, False, False]


def test_panel_builds_lookback_before_excluding_cycle_days():
    dates = pd.bdate_range("2021-12-29", periods=4, name="date")
    calendar = pd.DataFrame({"cycle_week": [1, 1, 3, 3], "in_paper_window": [True, False, True, True]}, index=dates)
    returns = pd.Series([0.1, 0.2, 0.0, 0.4], index=dates)
    panel = regression_panel(calendar, returns, [dates[1]])
    assert panel["excess_return_pct"].tolist() == [0.1, 0.0, 0.4]
    assert panel["after_board_meeting"].tolist() == [False, True, True]
    with pytest.raises(ValueError, match="returns do not cover"):
        regression_panel(calendar, returns.drop(dates[-1]), [])


def test_meeting_reconciliation_limits_dates_to_public_overlap():
    dates = pd.to_datetime(["2001-05-18", "2001-05-21", "2001-05-22", "2001-05-23", "2017-01-02"])
    official = pd.DataFrame({"date": dates[[0, 1, 2, 4]], "source": "Fed minutes"})
    authors = pd.DataFrame({"board_meeting": [True, True, False, True, True]}, index=dates)
    audit = meeting_reconciliation(official, authors)
    assert audit["date"].tolist() == list(dates[1:4])
    assert audit["status"].tolist() == ["matched", "federal_reserve_only", "author_only"]


def test_official_calendar_drops_fomc_decision_dates_and_weekends():
    dates = pd.to_datetime(["2008-03-16", "2008-03-17", "2008-03-18"])
    official = pd.DataFrame({"date": dates, "source": "Fed minutes"})
    calendar = pd.DataFrame({"date": dates, "is_scheduled_meeting_day": [False, False, True]})
    authors = pd.DataFrame({"board_meeting": [False, True, False]}, index=dates)
    events = standalone_meetings(official, calendar)
    assert events["date"].tolist() == [dates[1]]
    audit = meeting_reconciliation(events, authors)
    assert audit["status"].tolist() == ["matched"]


def test_table6_estimates_groups_against_odd_without_board_meeting():
    groups = [(0, True), (2, True), (4, True), (6, True), (0, False), (3, True), (-1, False)]
    panel = pd.DataFrame([(week, after, mean + scale * noise)
        for scale, ((week, after), mean) in enumerate(zip(groups, [6, 5, 4, 3, 2, 1, -1]), start=1)
        for noise in [-0.2, 0, 0.2]], columns=["cycle_week", "after_board_meeting", "excess_return_pct"])
    estimates = fit_table6(panel)
    assert estimates["coefficient"].tolist() == pytest.approx([7, 6, 5, 4, 3, 2, -1])
    assert estimates["group_observations"].tolist() == [3] * 7
    # Each group mean has variance scale squared / 75 after HC1 adjustment.
    variances = [(scale**2 + 7**2) / 75 for scale in range(1, 7)] + [7**2 / 75]
    assert estimates["std_error_hc1"].tolist() == pytest.approx([sqrt(value) for value in variances])
    with pytest.raises(ValueError, match="replication failed"):
        check_replication(estimates)


def test_report_significance_tracks_estimates_in_each_sample(tmp_path):
    terms = [f"week_{week}_after" for week in (0, 2, 4, 6)]
    original = pd.DataFrame({"coefficient": [0.17, 0.17, 0.15, 0.16],
                             "p_value": [0.001, 0.002, 0.015, 0.14],
                             "group_observations": [10, 10, 10, 10]}, index=terms)
    full = original.assign(p_value=[0.002, 0.01, 0.049, 0.05])
    later = original.assign(coefficient=[-0.12, -0.08, -0.02, 1.49],
                            p_value=[0.69, 0.51, 0.85, 0.25])
    comparison = {"Author dates": original.copy(), "Reconstructed dates": original}
    audit = pd.DataFrame({"status": ["matched"]})

    write_report_summary(audit, comparison, full, later, "2026-09-30", tmp_path)
    macros = (tmp_path / "table6_summary.tex").read_text()
    assert r"\newcommand{\TableSixCommonSignificantCount}{3}" in macros
    assert r"\newcommand{\TableSixCommonSignificantWeeks}{weeks 0, 2, and 4}" in macros
    assert r"Weeks 0 and 2 are significant at the 1\% level, and week 4 is significant at the 5\% level." in macros
    assert r"Week 0 remains significant at the 1\% level, and weeks 2 and 4 are significant at the 5\% level." in macros
    assert r"\newcommand{\TableSixLateSignificantCount}{0}" in macros
    assert r"\newcommand{\TableSixPatternDisappears}{1}" in macros

    comparison["Author dates"].loc[terms[:3], "p_value"] = [0.06, 0.04, 0.05]
    full["p_value"] = 0.20
    later.loc[terms[2], "p_value"] = 0.03
    write_report_summary(audit, comparison, full, later, "2026-09-30", tmp_path)
    macros = (tmp_path / "table6_summary.tex").read_text()
    assert r"\newcommand{\TableSixCommonSignificantCount}{1}" in macros
    assert r"\newcommand{\TableSixCommonSignificantWeeks}{week 2}" in macros
    assert r"None of the four post-meeting even-week estimates are significant at the 5\% level." in macros
    assert r"\newcommand{\TableSixLateSignificantCount}{1}" in macros
    assert r"\newcommand{\TableSixLateSignificantWeeks}{week 4}" in macros
    assert r"\newcommand{\TableSixPatternDisappears}{0}" in macros


@pytest.mark.integration
def test_table6_published_benchmark():
    authors_path = author_input_path()
    calendar_path = config("DATA_DIR") / "clean/fomc_calendar_daily.parquet"
    if not (authors_path.is_file() and calendar_path.is_file()):
        pytest.skip("Requires the authors' local archive and the shared calendar")
    calendar = pd.read_parquet(calendar_path).set_index("date").loc[REPLICATION_START_DATE:REPLICATION_END_DATE]
    authors = read_author_data(authors_path)
    panel = regression_panel(calendar, authors["excess_return_pct"], authors.index[authors["board_meeting"]])
    estimates = fit_table6(panel)
    check_replication(estimates)
    assert significance_stars(estimates.at["week_4_after", "p_value"]) == "***"
