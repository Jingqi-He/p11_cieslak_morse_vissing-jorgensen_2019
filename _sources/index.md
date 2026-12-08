# Stock Returns over the FOMC Cycle


```{raw} html
<p class="cb-freshness">Code updated <time class="cb-relative-time" datetime="2026-12-08T05:57:21+00:00" title="2026-12-08 05:57 UTC">2026-12-08</time></p>
```


Last updated: {sub-ref}`today`



```{toctree}
:maxdepth: 1
:caption: Project Notes

project_overview
```



## Table of Contents

```{toctree}
:maxdepth: 1
:caption: Notebooks 📖
Part A calendar walkthrough <cb/notebooks/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/02_fomc_calendar>
```



```{toctree}
:maxdepth: 1
:caption: Pipeline Charts 📈
cb/charts.md
```

```{postlist}
:format: "{title}"
```


```{toctree}
:maxdepth: 1
:caption: Pipeline Dataframes 📊
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/author_calendar_reference.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/author_scheduled_meetings.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/board_meetings_fed.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/calendar_reconciliation.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/calendar_validation_by_cycle_day.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/calendar_validation_by_year.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/fed_funds_target.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/figure1_original.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/figure1_updated.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/fomc_calendar_daily.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/fomc_meetings.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4a_1994_2016.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4a_1994_latest.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4a_2017_latest.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4a_regimes.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4b_1994_2016.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_paper_check.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_regimes.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_1994_2008.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_1994_2008_published.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_1994_latest.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_data_1994_2008.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_press_conference.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/size_extension.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table2_ftse_later_results.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table2_ftse_results.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table2_msci_results.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table2_source_comparison.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table6_board_audit.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table6_date_comparison.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table6_replication.md
cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table6_update.md
```




```{toctree}
:maxdepth: 1
:caption: Pipeline Files 🗂️
cb/files/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/board_minutes.md
cb/files/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/fed_calendar_pages.md
```






## Pipeline Specs
| Pipeline Name                   | Stock Returns over the FOMC Cycle                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019](./index.md)              |
| Maintainer                      | FINM 32800 Project 11 Team               |
| Contributors                    | FINM 32800 Project 11 Team |
| Repository                     | https://github.com/Jingqi-He/p11_cieslak_morse_vissing-jorgensen_2019                  |
| Pipeline Web Page               | <a href="https://jingqi-he.github.io/p11_cieslak_morse_vissing-jorgensen_2019/">Pipeline Web Page</a> |
| Date of Last Code Update        | 2026-12-08 05:57:21 UTC           |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:author_calendar_reference](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/author_calendar_reference.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:author_scheduled_meetings](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/author_scheduled_meetings.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:board_meetings_fed](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/board_meetings_fed.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:calendar_reconciliation](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/calendar_reconciliation.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:calendar_validation_by_cycle_day](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/calendar_validation_by_cycle_day.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:calendar_validation_by_year](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/calendar_validation_by_year.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:fed_funds_target](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/fed_funds_target.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:figure1_original](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/figure1_original.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:figure1_updated](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/figure1_updated.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:fomc_calendar_daily](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/fomc_calendar_daily.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:fomc_meetings](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/fomc_meetings.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_figure4a_1994_2016](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4a_1994_2016.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_figure4a_1994_latest](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4a_1994_latest.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_figure4a_2017_latest](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4a_2017_latest.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_figure4a_regimes](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4a_regimes.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_figure4b_1994_2016](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4b_1994_2016.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_paper_check](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_paper_check.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_regimes](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_regimes.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_table9_1994_2008](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_1994_2008.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_table9_1994_2008_published](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_1994_2008_published.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_table9_1994_latest](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_1994_latest.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_table9_data_1994_2008](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_data_1994_2008.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_table9_press_conference](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_press_conference.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:size_extension](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/size_extension.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table2_ftse_later_results](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table2_ftse_later_results.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table2_ftse_results](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table2_ftse_results.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table2_msci_results](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table2_msci_results.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table2_source_comparison](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table2_source_comparison.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table6_board_audit](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table6_board_audit.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table6_date_comparison](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table6_date_comparison.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table6_replication](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table6_replication.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table6_update](cb/dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table6_update.md)<br>  |


**Build Commands:**
```
doit
```


FINM 32800 Project 11: replication and extension of Cieslak, Morse and
Vissing-Jorgensen (2019), *Journal of Finance*, 74(5), 2201-2248.
[Paper and published replication supplement](https://doi.org/10.1111/jofi.12818).

The project builds and validates a shared FOMC calendar from official Fed
records. It reproduces and updates Figures 1, 2 and 4 and Tables 2, 6 and 9.
The extension compares FOMC-cycle return spreads for small and large stocks.
The repository uses the ChartBook template recorded in `.cruft.json`.

## Run from a clean clone

Use Python **3.12** and a TeX Live/MacTeX installation providing `latexmk` and
`pdflatex`. Run all commands from the repository root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-part-c.txt
```

Windows: use `py -3.12 -m venv .venv`, then `.venv\Scripts\Activate.ps1`.
Then run the same `python -m pip install` command.

Prepare these three inputs for the full build. The paths below assume the
default data directory, `_data`.

1. **Authors' data for Tables 2 and 6.** Open
   [Supporting Information on Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1111/jofi.12818#support-information-section),
   download `jofi12818-sup-0002-ReplicationCode.zip`, and save it as
   `_data/raw/authors/replication.zip`. The pipeline also accepts the extracted
   `_data/raw/authors/fomc_data_base.dta` from that archive. If the ZIP is
   unavailable directly, open the journal page through your institutional library.
2. **WRDS for the Table 2 update.** Use a WRDS account with access to the
   Datastream index table. Set `WRDS_USERNAME` in a local `.env` and configure
   PostgreSQL credentials as described under [Table 2 inputs and runs](#table-2-inputs-and-runs).
   The build also accepts an existing cache for the committed dates at
   `_data/raw/wrds/table2_ftse_levels_1994-01-01_2026-12-03.parquet`.
3. **Daily size portfolios for the extension.** Download the
   [Ken French size portfolio ZIP](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/Portfolios_Formed_on_ME_daily_CSV.zip)
   and extract its CSV to `_data/raw/Portfolios_Formed_on_ME_daily.csv`.

The pipeline downloads the Fed calendar and Board minutes, the FRED target
series, and the daily Fama-French factors as needed. Run the full build from
the repository root.

```bash
python -m doit
```

This runs the project tests and builds the combined PDF
(`_output/part_c_report.pdf`) and the local ChartBook site (`docs/index.html`).
Use `doit figure1` to build the Part B exhibits independently.

For Part A alone, install `requirements-part-a.txt`. Then `doit part_a` builds
the standalone calendar, notebook and report without a WRDS login or the full
author archive.

To run the Part A data, exhibits and tests without LaTeX, use the following command.

```bash
doit part_a_data
```

Principal outputs:

| Output | Path |
|---|---|
| Shared daily calendar, CSV and Parquet | `_data/clean/fomc_calendar_daily.*` |
| Meeting/event inventory, CSV and Parquet | `_data/clean/fomc_meetings.*` |
| Independent date-by-date audit | `_data/clean/calendar_reconciliation.parquet` |
| Figure 2 | `_output/figure2_fomc_meeting_timing.{pdf,png,svg,html}` |
| Updated Figure 2 | `_output/figure2_fomc_meeting_timing_updated.{pdf,png,svg,html}` |
| Validation table and underlying counts | `_output/calendar_validation_by_year.csv`, `_output/calendar_validation_table.tex` |
| Validation figure | `_output/calendar_validation_by_cycle_day.{pdf,png,svg,html}` |
| Missing-date and label-error audit files | `_output/calendar_unmatched_dates.csv`, `_output/calendar_label_mismatches.csv` |
| Explicitly excluded long-cycle dates | `_output/calendar_excluded_dates.csv` |
| Validation result and captions | `_output/calendar_validation_summary.json`, `_output/calendar_captions.json` |
| Executed walkthrough notebook | `_output/02_fomc_calendar.ipynb` |
| Part A and Table 2 interim report | `_output/project_report.pdf` |
| Combined report with Parts A-D and the size extension | `_output/part_c_report.pdf` |
| Table 2 replication and update | `_output/table2_msci.*`, `_output/table2_ftse.*` |
| Table 2 post-2016 regressions | `_output/table2_ftse_later.*` |
| Table 2 data checks | `_output/table2_source_comparison.csv`, `_output/table2_matched_source_regressions.csv`, `_output/table2_ftse_quote_gaps.csv` |
| Local ChartBook site | `docs/index.html` |

The [published ChartBook site](https://jingqi-he.github.io/p11_cieslak_morse_vissing-jorgensen_2019/)
includes the project exhibits, data catalog, and calendar walkthrough notebook.
To preview a local build, run `python -m http.server 8000 --directory docs` and
open <http://localhost:8000>.

## Table 2 inputs and runs

For the original-sample check, download
[`jofi12818-sup-0002-ReplicationCode.zip` from Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1111/jofi.12818#support-information-section).
Save it under `_data/raw/authors/replication.zip`. An extracted
`_data/raw/authors/fomc_data_base.dta` also works. The task verifies the Stata
file against the SHA-256 recorded by Part A. It reads `ret_DMxUS` and `ret_EM`
in their original units and checks every reported coefficient, robust
t-statistic, significance mark and observation count for 1994-2016.

For the updated table, set `WRDS_USERNAME` in `.env` and configure PostgreSQL
credentials for `wrds-pgdata.wharton.upenn.edu:9737`, database `wrds`. Use a
standard `.pgpass` file, or `%APPDATA%/postgresql/pgpass.conf` on Windows. The
connection verifies the WRDS certificate and host name against the Requests CA
bundle. A local cache for the committed start and end dates can also be reused.
The query takes `pi_` in USD for FTSE Developed ex US (`AWDVXU$`) and
FTSE Emerging (`AWALEG$`) from `tr_ds_equities.wrds_ds_indexmerged`. Raw inputs
and vendor series stay in `_data`.

```bash
doit table2_replication_check
doit table2_wrds
doit table2_source_comparison
```

Both analyses put returns on the full weekday grid before shifting one row
forward. FTSE returns require quotes on consecutive weekdays. A missing weekday
quote also makes the next weekday's one-day return unavailable. The update
reports its last regression date after the shift and caps both markets at their
common available endpoint. The WRDS task also estimates the same models on dates
after the original sample. The source-comparison task reports same-date return
correlations, absolute differences and quote gaps in the original sample. It
also re-runs all four specifications on identical dates for MSCI, FTSE and the
paired return difference, then supplies the comparison numbers for the report.

Run `python src/pull_table2_wrds.py --refresh` to refresh the cached WRDS request.
Run `doit table2_report` for the Part A and Table 2 report or
`doit part_c_report` for the combined report with all parts and the size extension.

## Samples and configuration

`src/settings.py` commits `START_DATE = "1994-01-01"`,
`END_DATE = "2026-12-03"` and the original 1994-2016 replication window.
These dates ignore environment and command-line overrides. To update the sample,
edit and commit the constants, refresh source pages, and run `doit` again.
Every affected downstream stage depends directly or transitively on settings.
Data availability for return analyses is handled by Parts B-D and the extension;
the calendar cutoff does not imply that a return provider has data through it.

Optional `.env` variables are `DATA_DIR`, `OUTPUT_DIR`, `MANUAL_DATA_DIR` and
`BASE_DIR`; relative paths are resolved against the project root. Defaults work
without a `.env`. See `.env.example`. Generated data and outputs are ignored by
Git. The site builder stages declared assets at their manifest paths when the
machine-specific data/output directories are elsewhere. Analysis uses the
configured paths throughout.

Cached source pages are reused. To request fresh copies explicitly:

```bash
python src/pull_fomc_sources.py --refresh
doit
```

## Calendar conventions and shared interface

The shared file has one row per **Monday-Friday date**, including exchange
holidays and extraordinary closures. The original paper retains those weekdays
and assigns zero stock and bill returns on market closures. Parts using US returns
must distinguish closure dates from unexplained gaps on market-open dates.

- Day 0 is the final day of a scheduled policy meeting, including the second day
  of a two-day meeting.
- Weekends do not advance the clock. Weekday holidays do.
- The six weekdays before the next scheduled meeting are days -6 through -1,
  overriding positive labels from the previous meeting.
- Week -1 is days -6 to -2; week 0 is -1 to 3; week 1 is 4 to 8; week 2 is 9 to 13;
  weeks 3-6 continue in five-weekday blocks. Even weeks are 0, 2, 4, 6.
- Unscheduled meetings, conference calls and notation votes remain in the event
  inventory but do not reset the clock. Cancelled scheduled meetings do not reset it.
- The September 15, 2003 communications-practices session is distinguished from
  the September 16 policy decision using the official agenda.
- The cancelled March 17-18, 2020 meeting is retained with a cancellation flag.
  The March 15 emergency meeting is unscheduled; neither resets the baseline
  clock. This produces a long cycle, explicitly flagged in the daily output.
- Dates beyond day 33 retain their day count and `cycle_week_unbounded`, but
  `cycle_week` is missing and `in_paper_window` is false. Filter this flag before
  comparing even with odd weeks.
- Both adjacent years are loaded to resolve the sample's boundary cycles. Upcoming scheduled meetings provide known premeeting context. Future meetings
  are excluded from completed-meeting histograms.

Full column definitions and join guidance are in
[the shared calendar contract](docs_src/dataframes/fomc_calendar_daily.md).
Use `date` as a one-to-one join key. `cycle_id` is the associated decision date
and switches at day -6; the unmodified distance columns support event windows.

```python
import pandas as pd
from settings import config  # scripts under src/; otherwise set PYTHONPATH=src

calendar = pd.read_parquet(config("DATA_DIR") / "clean/fomc_calendar_daily.parquet")
analysis_dates = calendar.loc[calendar["in_paper_window"]]
# returns must have unique datetime64 date keys.
joined = analysis_dates.merge(returns, on="date", how="left", validate="one_to_one")
```

The NYSE holiday/session indicator comes from the pinned
`pandas-market-calendars` package. International-market date shifts belong in
Part C; they do not change the shared US cycle labels.

## Independent data validation

The baseline calendar is constructed **only from Federal Reserve pages**:
[historical records](https://www.federalreserve.gov/monetarypolicy/fomc_historical.htm)
and [current calendars](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm).
Raw pages, their URLs and SHA-256 hashes are cached in `_data/raw/`.

The authors' published supplement contains `fomc_data_base.dta` and
`process_final_post_01.do`. The input contains meeting flags; the Stata program
constructs cycle-day and week labels. The small committed file
`data_manual/author_scheduled_meetings.csv` projects **only the 275 factual meeting
dates** from that input. `author_reference_provenance.json` records the source,
archive/input/code/projection hashes and full original weekday-grid coverage.
No return data, vendor series, full Stata input or third-party code is committed.
This calendar-only reference lets a clean clone validate without depending on
Wiley's download client compatibility.

`src/author_reference.py` independently implements the Stata lag/lead rules on the
authors' complete weekday grid. It does not import or call the Fed calendar builder.
To verify the compact reference against the original full supplement, optionally
download the journal's **ReplicationCode.zip** to `_data/raw/authors/replication.zip`:

```bash
python src/author_reference.py --verify-archive _data/raw/authors/replication.zip
```

The optional `python src/pull_fomc_sources.py --include-authors` attempts that
public download automatically. Wiley returns HTTP 403 for some automated clients;
the full build uses the versioned calendar-only reference and does not need this
optional archive download.

Acceptance thresholds in `src/calendar_contract.py` were fixed before inspecting
the reconciliation: **zero day/week/meeting-flag errors and zero unmatched dates**.
The expected original sample has 184 meetings, 6,000 weekdays and 5,997 analysis
days after excluding three days beyond day 33. The pipeline outer-joins all
6,000 dates before exclusions and reports missing dates on each side separately.
The validation table and figure show both errors and coverage. Exact calendar
agreement does not validate returns or establish that the return effect persists.

## Pipeline and tests

```text
Fed HTML -> clean event inventory -> shared weekday calendar
                                      |
author meeting-date facts -> independent Stata-rule reference
                                      |
                         outer-join validation + exact checks
                                      |
                    figures/table -> notebook + report + site
```

`dodo.py` declares explicit producer task chains, source-file dependencies and
generated targets for each stage. Each producer also depends on `dodo.py`, so
changes to orchestration invalidate existing outputs.
Cleaning and date labeling live in `src/clean_fomc_calendar.py`; validation is in
`src/validate_fomc_calendar.py`; exhibit generation is separate.

```bash
doit list
pytest -q
```

The tests cover two-day/cross-month meetings, prior-year context, cycle/week
boundaries, holiday counting, unscheduled and cancelled meetings, the 2003 special
session, invalid anchors, duplicate/missing dates and fixed sample configuration.
Tests on built real data skip only if data has not yet been built. The required
pipeline and GitHub Actions first build the public sources, then run all tests,
including real-data validation. There are no credential-dependent Part A tests.

PR-review regressions also cover environment-root overrides, next-year cycle
context, concurrent source refreshes, failed calendar-format publication, and
ChartBook's in-process entry point. Downloads use unique temporary files. Both
calendar formats are staged before publication; a failed staging operation keeps
the old generation, while failed publication removes incomplete calendar outputs.
The site builder calls the pinned ChartBook Python entry point with literal
arguments and restores its temporary working-directory/environment changes.

## Extension (team-supplied pitch)

**Question:** Does the FOMC even-minus-odd return spread differ between small and
large caps after accounting for market beta?

The extension uses the smallest and largest value-weighted US size-decile
portfolios from the Kenneth French Data Library. The extension will report each
portfolio's even- and odd-week excess returns, raw and beta-adjusted differences,
and Newey-West 95% confidence intervals for 1994-2016 and 2017 through the latest
common available date. A small-minus-large return regression will include an
even-week indicator, market excess return and their interaction, allowing beta to
differ by cycle-week type. A robustness version excludes week 0 and compares
weeks 2, 4, 6 with the same odd-week observations.

The intended user can supply two documented daily return series and rerun this
comparison. Acceptance depends on reproducible estimates, confidence intervals
and observation counts regardless of the estimates' signs or significance.
Part A supplies the shared `is_even_week`, `is_week_zero`,
`is_even_week_ex_week_zero` and `in_paper_window` fields and independent validation;
the size analysis uses those shared labels.

Download the [daily size portfolios CSV](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/Portfolios_Formed_on_ME_daily_CSV.zip)
and extract it as `_data/raw/Portfolios_Formed_on_ME_daily.csv`. Run
`doit size_extension` to generate the CSV, HTML and LaTeX tables. The
combined report and ChartBook also build these results. The post-2016 sample
ends at the earlier of September 30, 2026 and the last common input date.
Market closures on the shared weekday calendar contribute zero returns.
Newey–West uses five
lags in the retained observation sequence.

## Team integration and contribution credit

Parts B-D should consume the shared calendar rather than maintaining new copies.
Part A report content and generated exhibit inputs can be included in the final
single group report. The current ChartBook catalog registers Part A's source,
clean, reference, audit and exhibit data and can be extended with the other parts.
The original template's unrelated examples remain available but do not run in the
Part A build.

Submit this contribution through a PR reviewed by a teammate, and review a
teammate's PR, to preserve the rubric's individual-contribution evidence. The
local implementation does not itself create, review or merge a GitHub PR.

### Part B - Figure 1

Place the [daily Fama/French 3 Factors CSV](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_daily_CSV.zip)
in `_data/raw/F-F_Research_Data_Factors_daily.csv` (or the corresponding
directory under your configured `DATA_DIR`). Record the data vintage when
reporting your results. Run `doit figure1` to build the shared calendar and
generate the original and updated figures and their underlying CSVs in
`_output/figure1/`.

Returns are compounded separately for equities and Treasury bills over five
weekdays starting on the plotted day. Market holidays carry zero returns.
Post-meeting start dates within six weekdays of the next scheduled meeting are
excluded from the post-meeting profile. The update shows both the full available
sample and the separate 2017-onward profile, both capped at September 30, 2026. The build checks that all 40 original
cycle days are present and compares the four published even-week starting
returns to a fixed tolerance of 1 basis point. The shared Parquet calendar
is the default input for both Figure 1 and the ChartBook daily calendar.

### Part C - Table 6

Reuse the verified authors' ZIP or extracted Stata input from Table 2.
Use the same daily Fama-French file as Figure 1. Keep both raw inputs outside Git. The Board minutes
downloader uses the Fed's [archive](https://www.federalreserve.gov/monetarypolicy/discountrate-archive.htm)
and [current index](https://www.federalreserve.gov/monetarypolicy/discount-rate-minutes.htm).

```bash
doit board_meetings            # Pull and parse the public calendar, no return data needed
doit table6_replication_check  # Original returns and Board dates, 1994-2016
doit table6_update             # Public reconstruction, same-sample comparison and update
doit part_c_report            # Build the combined PDF for Parts A-D
doit build_chartbook_site      # Build the site with the same exhibits
```

The reconstruction uses the authors' dated flags before May 21, 2001. Starting
that day, it reads meeting-date headings from the public minutes and keeps
standalone weekday Board records. The extractor filters weekend dates and
discount-rate actions on scheduled FOMC decision dates before writing the calendar.
This follows the author flags in the public overlap. The audit also records the
Fed's cancellation of the October 5, 2015 meeting. Each meeting from the public
minutes links back to its PDF and page. To refresh the indexes and minutes PDFs, run
`python src/pull_board_meetings.py --refresh`.

The regression reuses Part A's weekday calendar and Part B's daily market excess
returns. Its Board flag uses the preceding five weekdays before limiting the
estimation to the paper's cycle days. Returns enter in percentage points with
HC1 inference. The author-input build checks the published sample size exactly
and the coefficient and t-statistic at the precision shown in the paper. The
update shares Figure 1's committed daily return cutoff and ends earlier if the
calendar, return file or eligible Board dates end earlier. Its
same-period comparison changes only the meeting date source.

| Output | Path |
|---|---|
| Official standalone Board dates and overlapping date audit | `_data/clean/board_meetings_fed.csv`, `_data/clean/table6_board_audit.csv` |
| Author-data replication | `_output/table6_replication.{csv,html,tex}` |
| Same-date and same-return comparison | `_output/table6_date_comparison.{csv,html,tex}` |
| Reconstructed estimates for 1994-2016, full sample, and 2017 onward | `_output/table6_update.{csv,html,tex}` |
| LaTeX report section and generated findings | `reports/table6_section.tex`, `_output/table6_summary.tex` |

### Part D - Figure 4 and Table 9

Run `doit part_d`. It builds the shared calendar, pulls the fed funds target from
FRED (`doit part_d_target`, no API key), and writes Figure 4, Table 9 and their
underlying CSVs to `_output/part_d/`.

The daily factor file described for Part B no longer has to be placed by hand.
If `_data/raw/F-F_Research_Data_Factors_daily.csv` is missing,
`doit fama_french_factors` downloads it from the Kenneth R. French Data Library,
checks it with Part B's reader, and records the source, download time, checksum
and date coverage in `F-F_Research_Data_Factors_daily_manifest.json`. doit runs
this before `figure1` and `part_d`. An existing file is never replaced, so a
chosen vintage stays fixed; delete it to fetch the current one.

On the ChartBook site, Figure 4, Table 9, their data and the comparison with
the paper are registered under the "Part D" tag, and a Part D page sits under
Project overview. `doit build_chartbook_site` runs Part D first, so the site
always shows the current outputs.

The FRED pull is cached: later runs reuse it, so results stay fixed to one data
vintage. `_data/clean/fed_funds_target_manifest.json` records when the series
were pulled, the target's coverage, and each raw file's observation range and
checksum. It is published in the same step as the target it describes. To move
to a newer vintage, run `doit forget part_d_target` and then `doit part_d`.
That re-pulls FRED, and Part D is rebuilt whenever the pulled target differs
from the cached one.

A pull is rejected, and nothing is written, if any of the following holds:

- a FRED value other than the "." missing marker is not a number;
- a series is empty;
- the point target and the target range do not meet;
- the target ends more than 31 days before the pull.

Table 9 only uses meetings whose outcome the cached target actually observes,
meaning at least three days past the meeting. A later meeting is left out
rather than forward-filled, so an old cache cannot record a zero change.
`part_d_sample_windows.csv` reports the target's coverage and the number of
meetings used.

Figure 4 sorts each weekday into quintiles of its excess return over days t-5
to t-1, with breakpoints set over all 1994-2016 days, and compares day-t returns
in even and odd weeks (Panel A) and in each week separately (Panel B). The
decomposition sums daily log market returns, as in Table 7 Panel B.

Table 9 follows the working-paper version that the course project description
links (February 2018). Each observation is one scheduled meeting in 1994-2008.
The target change since the previous meeting is regressed on two lags and on
the past-year sum of even-week excess returns on days after a market decline.
There is one column for each of three decline definitions: lowest-quintile
return over the past week; past week and past month; past week, month and
three months, with a month of 22 and three months of 65 weekdays. Changes are
computed among the sample's own meetings, so the first three drop out and
N = 117.

The paper does not state three choices. All three columns are reproduced by
using the upper limit of the target range after 2008, excluding the meeting day
from the look-back, and using Newey-West standard errors with 8 lags. The
one-year look-back reaches into 1993. Labels for 1993 therefore come from Part
A's `build_cycle_calendar`, and the build fails unless they equal the published
calendar on every overlapping date.

The published version (Journal of Finance, 2019) prints a different Table IX.
There, the first 1994 meetings take their changes and lags from late 1993
(N = 120), and the note gives Newey-West standard errors up to 7 lags. Part D
reproduces it too, as `table9_1994_2008_published`, and reports it next to the
working-paper table.

FRED dates target changes by effective date. Each post-1994 change is re-dated
to the announcement at most three days earlier. Scheduled meetings are searched
before conference calls and unscheduled meetings.

Before publishing, the 1994-2016 replication must meet the predeclared
`ACCEPTANCE` criteria in `src/build_part_d.py`:

- 5,997 days and Table 9 N = 117, exactly;
- Figure 4A lowest-quintile returns within 1 basis point;
- the log decomposition within 0.02;
- the Table 7 decline-day counts within 2 days.

The Table 9 coefficients and t-statistics are reported in `part_d_paper_check.csv`
against bands of 0.05 and 0.25 but are not enforced, because they depend on the
FRED vintage.

There are two kinds of update.

- **1994-latest (both exhibits):** reruns the paper's procedure on the longer
  sample. The paper sets its quintile cutoffs over its own full sample, so the
  cutoffs here are re-estimated over 1994-latest.
- **2017-latest (Figure 4):** an out-of-sample test. It keeps the 1994-2016
  cutoffs fixed, so no post-2016 information enters the sorting.

`part_d_sample_windows.csv` records which cutoffs each output used.

The course also asks the update to cover three policy regimes, reported in
`part_d_regimes.csv` and `figure4a_regimes`:

- **zero lower bound:** weekdays on which the upper limit of the target range
  is 0.25%, read from the target itself (2008-12-16 to 2015-12-15 and
  2020-03-16 to 2022-03-15);
- **press-conference era:** from 2011-04-27, the Chair's first post-meeting
  press conference;
- **2022-2023 hiking cycle:** 2022-03-16 to 2023-07-26, the first and last
  hikes.

All regimes sort with the fixed 1994-2016 cutoffs, so a decline means the same
thing in each. Table 9 is estimated only where there are at least 30 meetings
and 5 target moves. That holds in the press-conference era
(`table9_press_conference`). Because that era starts mid-history, its first
meetings take their changes and lags from the meetings just before it instead
of being dropped (`REGIME_TABLE9_HISTORY`). At the zero lower bound the target moved only on
the way down, so the regression has nothing to explain. The hiking cycle has
too few meetings. The summary explains each case, and Figure 4 covers all
three. `src/fed_funds_futures.py` loads
optional futures prices (see `data_manual/data_README.md`); Table 9 does not
use them.
