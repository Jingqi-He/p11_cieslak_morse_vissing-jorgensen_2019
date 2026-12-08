# Dataframe: `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:fomc_meetings` - Clean FOMC event inventory


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T05:57:24+00:00" title="2026-12-08 05:57 UTC">2026-12-08</time></p>
```


One row per official event, retaining start/end dates, original source label/URL, event type, cancelled/future indicators and is_cycle_anchor. Only scheduled, non-cancelled policy meetings reset cycle time. The September 15, 2003 communications session is separately identified using its official agenda. Sources include the prior year and future scheduled meetings for boundary context.


## DataFrame Glimpse

```text
Rows: 334
Columns: 10
$ meeting_start       <datetime[ns]> 1993-01-06 00:00:00, 1993-02-02 00:00:00, 1993-02-18 00:00:00, 1993-03-01 00:00:00, 1993-03-23 00:00:00
$ meeting_end         <datetime[ns]> 1993-01-06 00:00:00, 1993-02-03 00:00:00, 1993-02-18 00:00:00, 1993-03-01 00:00:00, 1993-03-23 00:00:00
$ event_type                   <str> 'conference_call', 'scheduled_meeting', 'conference_call', 'conference_call', 'scheduled_meeting'
$ is_scheduled                <bool> False, True, False, False, True
$ is_cancelled                <bool> False, False, False, False, False
$ is_cycle_anchor             <bool> False, True, False, False, True
$ source_label                 <str> 'January 6 Conference Call - 1993', 'February 2-3 Meeting - 1993', 'February 18 Conference Call - 1993', 'March 1 Conference Call - 1993', 'March 23 Meeting - 1993'
$ source_url                   <str> 'https://www.federalreserve.gov/monetarypolicy/fomchistorical1993.htm', 'https://www.federalreserve.gov/monetarypolicy/fomchistorical1993.htm', 'https://www.federalreserve.gov/monetarypolicy/fomchistorical1993.htm', 'https://www.federalreserve.gov/monetarypolicy/fomchistorical1993.htm', 'https://www.federalreserve.gov/monetarypolicy/fomchistorical1993.htm'
$ classification_note          <str> '', '', '', '', ''
$ is_future                   <bool> False, False, False, False, False


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:fomc_meetings`, of pipeline `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019`     |
| Where                          | `_data/clean/fomc_meetings.parquet`                                                                 |
| Content                        | `sha256:b053197900e49beaa829822b54b4dfbe9e13481927fbacdec3370d96c388f282` · 16,610 bytes · 334 rows · 10 columns                                                               |
| Built by                       | `doit` in `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019`                                 |
| Series                         | 9 columns documented                                             |



**Used by:** `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:chart/figure2_fomc_meeting_timing`, `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:chart/figure2_fomc_meeting_timing_updated`



## Dataframe Manifest

| Dataframe Name                 | Clean FOMC event inventory                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [fomc_meetings](../jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/fomc_meetings.md)                                       |
| Sources                        | file/fed_calendar_pages                                          |
| Providers                      | Federal Reserve Board                                        |
| Provider Links                 | https://www.federalreserve.gov/monetarypolicy/fomc_historical.htm                                   |
| Tags                           | Part A, Calendar, Data Construction                                             |
| How is data pulled?            | Parse cached official historical and current-calendar HTML.                                                   |
| Data available up to (min)     | 2027-11-17 00:00:00                                                             |
| Data available up to (max)     | 2027-11-17 00:00:00                                                             |
| Dataframe Path                 | `_data/clean/fomc_meetings.parquet`                                                        |


**Linked Charts:**


- [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:chart/figure2_fomc_meeting_timing](../../charts/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019.figure2_fomc_meeting_timing.md)

- [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:chart/figure2_fomc_meeting_timing_updated](../../charts/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019.figure2_fomc_meeting_timing_updated.md)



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

