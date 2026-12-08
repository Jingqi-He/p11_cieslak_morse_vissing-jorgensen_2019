# Dataframe: `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table2_ftse_later_results` - Table 2 post-2016 FTSE estimates


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T05:57:35+00:00" title="2026-12-08 05:57 UTC">2026-12-08</time></p>
```


Only aggregate model estimates. Uses the same USD FTSE indices and next-weekday return alignment as the full-sample update.


## DataFrame Glimpse

```text
Rows: 16
Columns: 10
$ column       <i64> 1, 1, 1, 2, 2
$ market       <str> 'developed_ex_us', 'developed_ex_us', 'developed_ex_us', 'developed_ex_us', 'developed_ex_us'
$ term         <str> 'week_0', 'weeks_2_4_6', 'const', 'week_0', 'week_2'
$ coefficient  <f64> -0.11905135244182684, -0.0476862445380258, 0.0583645199789198, -0.11905135244182694, -0.0386056096068033
$ robust_t     <f64> -2.236807135800784, -1.2077698880798509, 2.6493016905557174, -2.2359277148366625, -0.789531391324382
$ p_value      <f64> 0.025385272056637823, 0.22724805445502239, 0.00811572589627213, 0.02544297780134333, 0.4298751263438232
$ stars        <str> '**', null, '***', '**', null
$ observations <i64> 2547, 2547, 2547, 2547, 2547
$ first_date   <str> '2017-01-02', '2017-01-02', '2017-01-02', '2017-01-02', '2017-01-02'
$ last_date    <str> '2026-11-30', '2026-11-30', '2026-11-30', '2026-11-30', '2026-11-30'


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table2_ftse_later_results`, of pipeline `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019`     |
| Where                          | `_output/table2_ftse_later.csv`                                                                 |
| Content                        | `sha256:56ca0f7d1b428169a6700525e8b5761c53fd94d85f57ae5fc005eaf2a87da94a` · 1,864 bytes · 16 rows · 10 columns                                                               |
| Built by                       | `doit` in `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019`                                 |
| Series                         | 10 columns documented                                             |



**Used by:** `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:chart/table2_ftse_later`



## Dataframe Manifest

| Dataframe Name                 | Table 2 post-2016 FTSE estimates                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [table2_ftse_later_results](../jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table2_ftse_later_results.md)                                       |
| Sources                        | fomc_calendar_daily, WRDS LSEG Datastream                                          |
| Providers                      | LSEG Datastream via WRDS                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/pages/wrds-research/database-linking-matrix/linking-thomson-refinitiv-with-thomson-refinitiv-3/                                   |
| Tags                           | Part C, Update                                             |
| Dataframe Path                 | `_output/table2_ftse_later.csv`                                                        |


**Linked Charts:**


- [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:chart/table2_ftse_later](../../charts/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019.table2_ftse_later.md)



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

