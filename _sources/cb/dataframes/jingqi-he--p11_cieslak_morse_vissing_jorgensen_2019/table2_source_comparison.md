# Dataframe: `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table2_source_comparison` - MSCI and FTSE return comparison


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T05:57:39+00:00" title="2026-12-08 05:57 UTC">2026-12-08</time></p>
```


Same-date returns are compared only when both sources report a one-weekday return. Differences are expressed in basis points.


## DataFrame Glimpse

```text
Rows: 2
Columns: 6
$ market                       <str> 'developed_ex_us', 'emerging'
$ common_dates                 <i64> 5966, 5966
$ correlation                  <f64> 0.9976987473862047, 0.969379062544095
$ mean_absolute_difference_bp  <f64> 4.68465883306462, 17.63367855142445
$ missing_ftse_quotes          <i64> 17, 17
$ ftse_returns_after_quote_gap <i64> 17, 17


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:table2_source_comparison`, of pipeline `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019`     |
| Where                          | `_output/table2_source_comparison.csv`                                                                 |
| Content                        | `sha256:2b8c392d6abe5baf14294d68a2dc32d499cec751e73b6d36cdb9781d4e271d73` · 230 bytes · 2 rows · 6 columns                                                               |
| Built by                       | `doit` in `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019`                                 |
| Series                         | 6 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | MSCI and FTSE return comparison                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [table2_source_comparison](../jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/table2_source_comparison.md)                                       |
| Sources                        | Published replication archive, WRDS LSEG Datastream                                          |
| Providers                      | Cieslak, Morse and Vissing-Jorgensen, LSEG Datastream via WRDS                                        |
| Provider Links                 | https://doi.org/10.1111/jofi.12818, https://wrds-www.wharton.upenn.edu/pages/wrds-research/database-linking-matrix/linking-thomson-refinitiv-with-thomson-refinitiv-3/                                   |
| Tags                           | Part C, Validation                                             |
| Dataframe Path                 | `_output/table2_source_comparison.csv`                                                        |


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

