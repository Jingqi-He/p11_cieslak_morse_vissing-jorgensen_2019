# Small calendar reference facts

`author_scheduled_meetings.csv` contains only scheduled meeting dates selected from
`fomc==1` in the authors' published `fomc_data_base.dta`. Dates are factual calendar
information; the original full replication archive retains its own rights and is
not committed. No vendor return or other market series is included here.

`author_reference_provenance.json` identifies the journal landing/download pages,
ZIP member names, content hashes and complete weekday-grid limits. The
calendar-only projection is hash-checked before reference-label reconstruction.

The production calendar is independently scraped from the Federal Reserve, not
from this reference. To recheck the projection against the original archive, use:

```bash
python src/author_reference.py --verify-archive _data/raw/authors/replication.zip
```

Do not put the full Stata input, vendor data, API keys or environment files here.

## Optional: `fed_funds_futures.csv` (Part D)

Daily settlement prices of generic 30-day fed funds futures, for futures-based
extensions. Part D's Figure 4 and Table 9 do not use this file. Columns:
`date` (YYYY-MM-DD) and `ff1`, `ff2`, ..., where `ffk` is the contract for the
k-th calendar month counting the current month as 1 (Bloomberg `FF1 Comdty`,
...). Values are prices; the implied rate is `100 - price`. Record the source
and pull date if you add it. Vendor data must not be committed.

