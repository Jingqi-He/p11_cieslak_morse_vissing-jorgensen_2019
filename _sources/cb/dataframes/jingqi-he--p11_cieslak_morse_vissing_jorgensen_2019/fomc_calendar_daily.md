# Dataframe: `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:fomc_calendar_daily` - Shared daily FOMC calendar


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T05:57:24+00:00" title="2026-12-08 05:57 UTC">2026-12-08</time></p>
```


# Shared calendar contract

One row per Monday-Friday date, including holidays and extraordinary NYSE closures.
`date` is unique, timezone-free, and stored as an ISO date in CSV. CSV and Parquet
versions are generated in `_data/clean/`. Weekends have no rows.

| Field | Meaning |
|---|---|
| `date` | Join key; all weekdays within the committed sample |
| `cycle_id`, `cycle_meeting_date` | ISO meeting-date identifier and typed date of the scheduled policy decision |
| `cycle_day` | Weekdays from that decision; the six premeeting weekdays are -6 to -1 |
| `cycle_week` | `floor((cycle_day+1)/5)` on days -6 through 33; missing outside this range |
| `cycle_week_unbounded` | Same formula without the paper-window restriction; diagnostic use |
| `in_paper_window` | Select before reproducing the paper's analysis |
| `is_even_week` | True only for paper weeks 0, 2, 4, 6 |
| `is_week_zero` | True on cycle days -1 through 3 |
| `is_even_week_ex_week_zero` | True only in paper weeks 2, 4, 6 |
| `days_since_scheduled_meeting` | Unmodified weekday distance from the most recent anchor |
| `days_to_next_scheduled_meeting` | Weekday distance to the next anchor, even in the premeeting region |
| `is_scheduled_meeting_day` | Scheduled, non-cancelled policy decision date |
| `has_unscheduled_event` | Unscheduled call, meeting, notation vote, or special session occurs that date |
| `has_cancelled_scheduled_meeting` | A cancelled scheduled meeting would have ended that date |
| `is_trading_day` | NYSE session according to pandas-market-calendars |
| `is_market_holiday` | Weekday without a NYSE session, including exceptional closures |
| `outside_paper_window` | Retained for audit, excluded under the paper's window rule |

Week 0 is days -1 through 3, week 1 is 4 through 8, week 2 is 9 through 13,
and so on. The next cycle owns days -6 through -1. `cycle_id` therefore switches
six weekdays before the scheduled meeting. Grouping by this identifier differs
from measuring returns strictly between two decisions. Use the explicit distance
columns when Parts B or D build event windows.

Two-day meetings use the last day. Weekday holidays advance the clock; return
calculations must assign the paper's zero returns on full market closures. Before
filling returns, check for unexplained missing observations on market-open dates.
For international returns, retain this US clock and apply the intended market-time-zone
shift in Part C.

Long cycles retain their day count. Always select `in_paper_window` before comparing
even and odd weeks. For the size-extension robustness test, then exclude
`is_week_zero`. Select the latest common date available in both return series
without changing calendar labels.

Source lineage: official Fed HTML -> event inventory -> shared daily calendar.
The author reference is separate and used only for reconciliation.



## DataFrame Glimpse

```text
Rows: 8589
Columns: 18
$ date                            <datetime[ns]> 1994-01-03 00:00:00, 1994-01-04 00:00:00, 1994-01-05 00:00:00, 1994-01-06 00:00:00, 1994-01-07 00:00:00
$ cycle_id                                 <str> '1993-12-21', '1993-12-21', '1993-12-21', '1993-12-21', '1993-12-21'
$ cycle_meeting_date              <datetime[ns]> 1993-12-21 00:00:00, 1993-12-21 00:00:00, 1993-12-21 00:00:00, 1993-12-21 00:00:00, 1993-12-21 00:00:00
$ cycle_day                                <i64> 9, 10, 11, 12, 13
$ in_paper_window                         <bool> True, True, True, True, True
$ cycle_week_unbounded                     <i64> 2, 2, 2, 2, 2
$ cycle_week                               <i64> 2, 2, 2, 2, 2
$ is_even_week                            <bool> True, True, True, True, True
$ is_week_zero                            <bool> False, False, False, False, False
$ is_even_week_ex_week_zero               <bool> True, True, True, True, True
$ days_since_scheduled_meeting             <i64> 9, 10, 11, 12, 13
$ days_to_next_scheduled_meeting           <i64> 24, 23, 22, 21, 20
$ is_scheduled_meeting_day                <bool> False, False, False, False, False
$ has_unscheduled_event                   <bool> False, False, False, False, False
$ has_cancelled_scheduled_meeting         <bool> False, False, False, False, False
$ is_trading_day                          <bool> True, True, True, True, True
$ is_market_holiday                       <bool> False, False, False, False, False
$ outside_paper_window                    <bool> False, False, False, False, False


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:fomc_calendar_daily`, of pipeline `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019`     |
| Where                          | `_data/clean/fomc_calendar_daily.parquet`                                                                 |
| Content                        | `sha256:b111d3abcff52914ed41a54c48224f769c09cb0362c8974628f4f2d3817f8b0b` · 104,356 bytes · 8,589 rows · 18 columns                                                               |
| Built by                       | `doit` in `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019`                                 |
| Series                         | 17 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Shared daily FOMC calendar                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [fomc_calendar_daily](../jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/fomc_calendar_daily.md)                                       |
| Sources                        | fomc_meetings, NYSE calendar from pandas-market-calendars                                          |
| Providers                      | Project 11 team / Federal Reserve Board                                        |
| Provider Links                 | https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm                                   |
| Tags                           | Part A, Calendar, Data Construction                                             |
| How is data pulled?            | Build weekday distances from classified scheduled anchors; annotate NYSE closures.                                                   |
| Data available up to (min)     | 2026-12-03 00:00:00                                                             |
| Data available up to (max)     | 2026-12-03 00:00:00                                                             |
| Dataframe Path                 | `_data/clean/fomc_calendar_daily.parquet`                                                        |


**Linked Charts:**

- None


## Pipeline Manifest

| Pipeline Name                   | Stock Returns over the FOMC Cycle                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019](../../../index.md)              |
| Maintainer                      | FINM 32800 Project 11 Team               |
| Contributors                    | FINM 32800 Project 11 Team |
| Repository                     | https://github.com/Jingqi-He/p11_cieslak_morse_vissing-jorgensen_2019                  |
| Pipeline Web Page               | <a href="https://jingqi-he.github.io/p11_cieslak_morse_vissing-jorgensen_2019/">Pipeline Web Page</a> |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:author_calendar_reference](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/author_calendar_reference.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:author_scheduled_meetings](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/author_scheduled_meetings.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:board_meetings_fed](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/board_meetings_fed.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:calendar_reconciliation](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/calendar_reconciliation.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:calendar_validation_by_cycle_day](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/calendar_validation_by_cycle_day.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:calendar_validation_by_year](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/calendar_validation_by_year.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:fed_funds_target](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/fed_funds_target.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:figure1_original](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/figure1_original.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:figure1_updated](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/figure1_updated.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:fomc_calendar_daily](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/fomc_calendar_daily.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:fomc_meetings](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/fomc_meetings.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_figure4a_1994_2016](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4a_1994_2016.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_figure4a_1994_latest](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4a_1994_latest.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_figure4a_2017_latest](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4a_2017_latest.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_figure4a_regimes](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4a_regimes.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_figure4b_1994_2016](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4b_1994_2016.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_paper_check](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_paper_check.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_regimes](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_regimes.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_table9_1994_2008](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_1994_2008.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_table9_1994_2008_published](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_1994_2008_published.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_table9_1994_latest](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_1994_latest.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_table9_data_1994_2008](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_data_1994_2008.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_table9_press_conference](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_press_conference.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:size_extension](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/size_extension.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table2_ftse_later_results](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table2_ftse_later_results.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table2_ftse_results](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table2_ftse_results.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table2_msci_results](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table2_msci_results.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table2_source_comparison](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table2_source_comparison.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table6_board_audit](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table6_board_audit.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table6_date_comparison](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table6_date_comparison.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table6_replication](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table6_replication.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table6_update](../../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table6_update.md)<br>  |


**Build Commands:**
```
doit
```

