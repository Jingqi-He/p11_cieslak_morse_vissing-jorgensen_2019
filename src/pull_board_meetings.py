"""Build the public Board discount-rate calendar from Federal Reserve minutes."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import hashlib
import re
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup
from filelock import FileLock
import pandas as pd
from pypdf import PdfReader

from atomic_io import publish_calendar_frames, published_files
from pull_fomc_sources import download
from settings import config


BASE = "https://www.federalreserve.gov/monetarypolicy/"
BOARD_INDEXES = {"archive.html": BASE + "discountrate-archive.htm", "current.html": BASE + "discount-rate-minutes.htm"}
# The Fed archive's 2007 link ends in b1.pdf; its published minutes are in a1.pdf.
PDF_LINK_FIXES = {"bcreg20070904b1.pdf": "/newsevents/pressreleases/files/monetary20070904a1.pdf", "monetary20070904b1.pdf": "/newsevents/pressreleases/files/monetary20070904a1.pdf"}
MONTH = r"January|February|March|April|May|June|July|August|September|October|November|December"
DATE_LINE = re.compile(rf"(?P<date>(?:{MONTH}) +\d{{1,2}}, *20\d{{2}})\.?", re.I)


def minutes_links(html, index_url):
    """Read the Fed PDF links and their date labels from one minutes index."""
    soup = BeautifulSoup(html, "html.parser")
    links = {}
    for anchor in soup.find_all("a", href=True):
        url = urljoin(index_url, anchor["href"].strip())
        parsed = urlsplit(url)
        label = anchor.get_text(" ", strip=True)
        if (parsed.scheme == "https" and parsed.netloc == "www.federalreserve.gov"
                and parsed.path.lower().endswith(".pdf") and "(PDF)" in label):
            corrected = PDF_LINK_FIXES.get(parsed.path.rsplit("/", 1)[-1])
            links[urljoin(url, corrected) if corrected else url] = label
    if not links:
        raise ValueError(f"No Board meeting PDFs found on {index_url}")
    return links


def board_directory():
    """Return the local cache for the public Board minutes."""
    return config("DATA_DIR") / "raw" / "board"


def download_minutes(directory, refresh=False):
    """Cache the indexes and their PDFs, keeping distinct URLs distinct."""
    links = {}
    for name, url in BOARD_INDEXES.items():
        path = directory / name
        download(url, path, refresh)
        links.update(minutes_links(path.read_bytes(), url))
    documents = [(url, label, directory / (hashlib.sha256(url.encode()).hexdigest()[:16] + ".pdf")) for url, label in links.items()]

    def cache_pdf(document):
        url, _, path = document
        download(url, path, refresh)
        return document

    with ThreadPoolExecutor(max_workers=6) as workers:
        return list(workers.map(cache_pdf, documents))


def meeting_headings(text):
    """Read standalone meeting-date lines, leaving dates embedded in prose out."""
    previous = ""
    for line in text.splitlines():
        normalized = " ".join(line.split())
        if not normalized or re.fullmatch(r"(?:Page\s*)?\d+", normalized, re.I):
            continue
        match = DATE_LINE.fullmatch(normalized)
        if match and not previous.endswith((",", ";", "--", ":")):
            date = re.sub(r", *", ", ", match["date"])
            yield pd.Timestamp(datetime.strptime(date, "%B %d, %Y"))
        previous = normalized


def parse_minutes(documents):
    """Extract all distinct Board dates with the pages that record each date."""
    records = []
    for url, label, path in documents:
        dates = {(date, page) for page, content in enumerate(PdfReader(path).pages, start=1) for date in meeting_headings(content.extract_text())}
        if not dates:
            raise ValueError(f"No meeting dates parsed from {label}: {url}")
        records.extend({"date": date, "source": f"{url}#page={page}"} for date, page in sorted(dates))
    return pd.DataFrame(records).groupby("date", as_index=False).agg(source=("source", lambda entries: " | ".join(sorted(set(entries)))))


def standalone_meetings(records, calendar):
    """Keep Board dates on the paper's weekday grid outside scheduled FOMC decisions."""
    scheduled = calendar.loc[calendar["is_scheduled_meeting_day"], "date"]
    eligible = records["date"].dt.dayofweek.lt(5) & ~records["date"].isin(scheduled)
    return records.loc[eligible].reset_index(drop=True)


def pull_board_meetings(refresh=False):
    """Extract the dated public minutes into the shared data directory."""
    clean = config("DATA_DIR") / "clean"
    directory = board_directory()
    directory.mkdir(parents=True, exist_ok=True)
    with FileLock(str(directory / ".refresh.lock")):
        with published_files(clean):
            calendar = pd.read_parquet(clean / "fomc_calendar_daily.parquet",
                                       columns=["date", "is_scheduled_meeting_day"])
        records = parse_minutes(download_minutes(directory, refresh))
        meetings = standalone_meetings(records, calendar)
        publish_calendar_frames({"board_meetings_fed": meetings}, clean)
    print(f"Extracted {len(meetings)} official Board dates through {meetings['date'].max():%Y-%m-%d}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="Refresh the Fed index pages and minutes PDFs.")
    pull_board_meetings(parser.parse_args().refresh)
