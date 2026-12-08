# Dataframe: `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_regimes` - Part D summary by policy regime


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T05:57:30+00:00" title="2026-12-08 05:57 UTC">2026-12-08</time></p>
```


Differences are even-week minus odd-week means of day-t excess returns, with heteroskedasticity-robust t-statistics. Table 9 is estimated only with at least 30 meetings and 5 target moves; the note column explains each regime.


## DataFrame Glimpse

```text
Rows: 3
Columns: 16
$ regime                       <str> 'zlb', 'press_conference', 'hiking_2022_2023'
$ description                  <str> 'Zero lower bound (target range 0-0.25%)', 'Press-conference era (from 2011-04-27)', '2022-2023 hiking cycle (2022-03-16 to 2023-07-26)'
$ periods                      <str> '2008-12-16 to 2015-12-15; 2020-03-16 to 2022-03-15', '2011-04-27 to 2026-09-30', '2022-03-16 to 2023-07-26'
$ weekdays                     <i64> 2323, 4001, 356
$ lowest_quintile_days         <i64> 432, 673, 95
$ q1_even_mean_bps             <f64> 32.554455445544555, 7.517123287671233, -4.771428571428573
$ q1_odd_mean_bps              <f64> -0.7304347826086965, 11.556430446194225, -4.58333333333333
$ q1_even_minus_odd_bps        <f64> 33.284890228153266, -4.039307158522995, -0.18809523809524023
$ q1_even_minus_odd_t          <f64> 2.0139123730443367, -0.30009488932181116, -0.005982346742479367
$ all_even_minus_odd_bps       <f64> 6.486025720591782, 1.4842053938380828, 5.619661767030204
$ all_even_minus_odd_t         <f64> 1.3391475706346612, 0.441995811301109, 0.39404596107671425
$ meetings                     <i64> 71, 123, 12
$ meetings_with_target_change  <i64> 2, 31, 11
$ net_target_change_bps        <f64> -225.0, 375.0, 525.0
$ table9_estimated            <bool> False, True, False
$ table9_note                  <str> 'The target moved at only 2 of 71 meetings, the moves into the zero lower bound; at every other meeting y = 0, so the regression has almost no variation to explain. Figure 4 still applies.', 'Estimated: 123 meetings, 31 with a target change.', 'Only 12 meetings (11 with a target change): too few to estimate four coefficients with Newey-West errors (8 lags).'


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:part_d_regimes`, of pipeline `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019`     |
| Where                          | `_output/part_d/part_d_regimes.csv`                                                                 |
| Content                        | `sha256:c4503f563b7a4b708eefa696053925d937a40259e81cc9be02c78730d441d1e2` · 1,315 bytes · 3 rows · 16 columns                                                               |
| Built by                       | `doit` in `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019`                                 |
| Series                         | 16 columns documented                                             |



**Used by:** `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:chart/part_d_regimes`



## Dataframe Manifest

| Dataframe Name                 | Part D summary by policy regime                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [part_d_regimes](../jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/part_d_regimes.md)                                       |
| Sources                        | part_d_figure4a_regimes, fed_funds_target, fomc_meetings                                          |
| Providers                      | Project 11 team                                        |
| Provider Links                 | https://github.com/Jingqi-He/p11_cieslak_morse_vissing-jorgensen_2019                                   |
| Tags                           | Part D, Update                                             |
| Dataframe Path                 | `_output/part_d/part_d_regimes.csv`                                                        |


**Linked Charts:**


- [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:chart/part_d_regimes](../../charts/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019.part_d_regimes.md)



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

