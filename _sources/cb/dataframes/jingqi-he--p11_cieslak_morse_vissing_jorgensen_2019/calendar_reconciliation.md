# Dataframe: `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:calendar_reconciliation` - Date-by-date calendar audit


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T05:57:24+00:00" title="2026-12-08 05:57 UTC">2026-12-08</time></p>
```


Outer join of all original-sample weekdays before any analysis-window exclusions. Comparable, unmatched-side, day-error, week-error and meeting-flag-error indicators prevent missing dates being silently discarded. Acceptance thresholds were fixed at zero errors and zero unmatched dates in src/calendar_contract.py before the comparison.


## DataFrame Glimpse

```text
Rows: 6000
Columns: 27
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
$ author_fomc                             <bool> False, False, False, False, False
$ author_cycle_day                         <i64> 9, 10, 11, 12, 13
$ author_cycle_week                        <i64> 2, 2, 2, 2, 2
$ _merge                                   <cat> both, both, both, both, both
$ comparable                              <bool> True, True, True, True, True
$ cycle_day_mismatch                      <bool> False, False, False, False, False
$ cycle_week_mismatch                     <bool> False, False, False, False, False
$ anchor_mismatch                         <bool> False, False, False, False, False
$ any_mismatch                            <bool> False, False, False, False, False


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:calendar_reconciliation`, of pipeline `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019`     |
| Where                          | `_data/clean/calendar_reconciliation.parquet`                                                                 |
| Content                        | `sha256:43bd96730a5c39b8c3eaf4ac6c0e20b985eb0c0b1381c14be5597d325110cbe0` · 82,230 bytes · 6,000 rows · 27 columns                                                               |
| Built by                       | `doit` in `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019`                                 |
| Series                         | 26 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Date-by-date calendar audit                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [calendar_reconciliation](../jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/calendar_reconciliation.md)                                       |
| Sources                        | fomc_calendar_daily, author_calendar_reference                                          |
| Providers                      | Project 11 team                                        |
| Provider Links                 | https://github.com/Jingqi-He/p11_cieslak_morse_vissing-jorgensen_2019                                   |
| Tags                           | Part A, Calendar, Validation                                             |
| How is data pulled?            | Outer join independently built original-sample calendars and compare labels exactly.                                                   |
| Data available up to (min)     | 2016-12-30 00:00:00                                                             |
| Data available up to (max)     | 2016-12-30 00:00:00                                                             |
| Dataframe Path                 | `_data/clean/calendar_reconciliation.parquet`                                                        |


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

