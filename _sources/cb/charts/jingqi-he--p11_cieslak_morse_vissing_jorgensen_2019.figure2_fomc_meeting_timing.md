---
date: "2026-12-07 23:57:33"
tags: "file/fed_calendar_pages"
category: "Part A, Replication, Calendar"
---

# Chart: Figure 2: FOMC meeting timing, 1994-2016
Original-sample histogram, one-day frequency bins and final-day meeting convention.


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-08T05:57:33+00:00" title="2026-12-08 05:57 UTC">2026-12-08</time> · Data updated <time class="cb-relative-time" datetime="2026-12-08T05:57:24+00:00" title="2026-12-08 05:57 UTC">2026-12-08</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/figure2_fomc_meeting_timing.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: file/fed_calendar_pages</p>
```
[Full Screen Chart](../download_chart/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/figure2_fomc_meeting_timing.html)




Reproduces Figure 2 from official Fed meeting dates. Scheduled completed policy meetings only; the embedded caption records sample counts, source and interpretation.



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:chart/figure2_fomc_meeting_timing`, of pipeline `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019`     |
| Where                          | `_output/figure2_fomc_meeting_timing.html`                                                                 |
| Content                        | `sha256:8be84cb5229f14a776b86b5d9bbb49bd656bf32853c306f83020497f17cd51e8` · 30,317 bytes                                                               |
| Built by                       | `doit` in `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019`                                 |


**Made from:**

- `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:fomc_meetings`: now at `sha256:b053197900e4…`





## Chart Specs

| Chart Name             | Figure 2: FOMC meeting timing, 1994-2016                                                   |
|------------------------|------------------------------------------------------------|
| Chart ID               | figure2_fomc_meeting_timing                                               |
| Tags                   | Part A, Replication, Calendar                                      |
| Data Frequency         | Irregular                                              |
| Observation Period     | Original replication sample or committed START_DATE through END_DATE, as shown in the caption.                                     |
| Lag in Data Release    | Generated when the pipeline runs.                                            |
| Data Release Timing    | On demand from cached public sources.                                         |
| Units                  | Meeting count                                                  |
| HTML Chart             | [HTML](../download_chart/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/figure2_fomc_meeting_timing.html)    |


## Dataframe Manifest

| Dataframe Name                 | Clean FOMC event inventory                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [fomc_meetings](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/fomc_meetings.md)                                       |
| Sources                        | file/fed_calendar_pages                                          |
| Providers                      | Federal Reserve Board                                        |
| Provider Links                 | https://www.federalreserve.gov/monetarypolicy/fomc_historical.htm                                   |
| Tags                           | Part A, Calendar, Data Construction                                             |
| How is data pulled?            | Parse cached official historical and current-calendar HTML.                                                   |
| Dataframe Path                 | `_data/clean/fomc_meetings.parquet`                                                        |


**Linked Charts:**


- [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:chart/figure2_fomc_meeting_timing](../charts/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019.figure2_fomc_meeting_timing.md)

- [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:chart/figure2_fomc_meeting_timing_updated](../charts/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019.figure2_fomc_meeting_timing_updated.md)



## Pipeline Manifest

| Pipeline Name                   | Stock Returns over the FOMC Cycle                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019](../../index.md)              |
| Maintainer                      | FINM 32800 Project 11 Team               |
| Contributors                    | FINM 32800 Project 11 Team |
| Repository                     | https://github.com/Jingqi-He/p11_cieslak_morse_vissing-jorgensen_2019                  |
| Pipeline Web Page               | <a href="https://jingqi-he.github.io/p11_cieslak_morse_vissing-jorgensen_2019/">Pipeline Web Page</a> |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:author_calendar_reference](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/author_calendar_reference.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:author_scheduled_meetings](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/author_scheduled_meetings.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:board_meetings_fed](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/board_meetings_fed.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:calendar_reconciliation](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/calendar_reconciliation.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:calendar_validation_by_cycle_day](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/calendar_validation_by_cycle_day.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:calendar_validation_by_year](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/calendar_validation_by_year.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:fed_funds_target](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/fed_funds_target.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:figure1_original](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/figure1_original.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:figure1_updated](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/figure1_updated.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:fomc_calendar_daily](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/fomc_calendar_daily.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:fomc_meetings](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/fomc_meetings.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_figure4a_1994_2016](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4a_1994_2016.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_figure4a_1994_latest](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4a_1994_latest.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_figure4a_2017_latest](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4a_2017_latest.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_figure4a_regimes](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4a_regimes.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_figure4b_1994_2016](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_figure4b_1994_2016.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_paper_check](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_paper_check.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_regimes](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_regimes.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_table9_1994_2008](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_1994_2008.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_table9_1994_2008_published](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_1994_2008_published.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_table9_1994_latest](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_1994_latest.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_table9_data_1994_2008](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_data_1994_2008.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_table9_press_conference](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_table9_press_conference.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:size_extension](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/size_extension.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table2_ftse_later_results](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table2_ftse_later_results.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table2_ftse_results](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table2_ftse_results.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table2_msci_results](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table2_msci_results.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table2_source_comparison](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table2_source_comparison.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table6_board_audit](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table6_board_audit.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table6_date_comparison](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table6_date_comparison.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table6_replication](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table6_replication.md)<br>  [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table6_update](../dataframes/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table6_update.md)<br>  |


**Build Commands:**
```
doit
```
