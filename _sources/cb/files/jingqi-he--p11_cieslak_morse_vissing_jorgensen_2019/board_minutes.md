# Files: `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:file/board_minutes` - Federal Reserve Board discount-rate minutes


```{raw} html
<p class="cb-freshness">Files updated <time class="cb-relative-time" datetime="2026-12-08T05:19:39+00:00" title="2026-12-08 05:19 UTC">2026-12-08</time></p>
```


The download task caches historical and current Board minutes locally.

## Files


**203 files**, 21.6 MB in all: 203 `.pdf`.

| File | Size |
|------|------|
| `00673054823ff15c.pdf` | 33.6 KB |
| `009a1c3a3733c2ed.pdf` | 14.5 KB |
| `021d0da81280cc99.pdf` | 14.7 KB |
| `02934819114c9261.pdf` | 17.1 KB |
| `02ae8fed3318ab91.pdf` | 11.7 KB |
| `02daaf7135449475.pdf` | 16.1 KB |
| `033b06291db5ab73.pdf` | 22.6 KB |
| `0355146d6a3990b6.pdf` | 70.0 KB |
| `08ba508693addd2d.pdf` | 16.0 KB |
| `0a817f9092c2cf31.pdf` | 18.3 KB |
| `0b39e03572916a2d.pdf` | 15.1 KB |
| `0bba0ea214c8882f.pdf` | 17.9 KB |
| `0cf281cc71735379.pdf` | 225.1 KB |
| `0f056d9ad0e32a46.pdf` | 12.9 KB |
| `1027548f6d504a06.pdf` | 8.1 KB |
| `10e07661bff7c41c.pdf` | 70.1 KB |
| `11a695f2551d548f.pdf` | 14.8 KB |
| `1240547c5aca8681.pdf` | 83.9 KB |
| `1400c78ae6c6de57.pdf` | 30.8 KB |
| `14b86608549facf7.pdf` | 18.4 KB |
| `16186eda3e1b479c.pdf` | 17.1 KB |
| `161d410abd8f0d7d.pdf` | 60.9 KB |
| `1826d731241976ef.pdf` | 13.5 KB |
| `19e4a3cb02a48685.pdf` | 74.2 KB |
| `1d688dfb7873af64.pdf` | 15.4 KB |
| `1ddd9dc4d26718cb.pdf` | 18.0 KB |
| `1fa78ec4eef36bce.pdf` | 17.8 KB |
| `1ffaf5bafc0335d9.pdf` | 11.7 KB |
| `213dda1db5dc6769.pdf` | 2.2 MB |
| `2361ccd54d0ade80.pdf` | 77.2 KB |
| `270a5353a9aeae9a.pdf` | 16.0 KB |
| `2789901ab323f7df.pdf` | 18.6 KB |
| `279d9ee4a3057f7f.pdf` | 17.0 KB |
| `286b370498c0f0f9.pdf` | 72.6 KB |
| `2a1e4d5eb72dbabd.pdf` | 11.4 KB |
| `2b4e848517f4fdbb.pdf` | 14.8 KB |
| `2c1702c25edfd266.pdf` | 15.6 KB |
| `30f117972f0760fc.pdf` | 16.5 KB |
| `31c2c27555b102eb.pdf` | 2.2 MB |
| `3217a0c0fbe03369.pdf` | 35.1 KB |
| `32a3e5d5a5da5a5d.pdf` | 13.7 KB |
| `32b7f7195b025891.pdf` | 18.3 KB |
| `38abde4d35d39977.pdf` | 15.3 KB |
| `393793a6bf5a41de.pdf` | 324.3 KB |
| `3a1ac3ce2ec410a6.pdf` | 32.7 KB |
| `3abd01c318eb86ce.pdf` | 16.4 KB |
| `3ae4dbbef97806f6.pdf` | 49.5 KB |
| `3b08b343355550c4.pdf` | 14.6 KB |
| `3b9f09d3b6027548.pdf` | 18.1 KB |
| `3e2eb4dd0af3a97b.pdf` | 13.8 KB |

And 153 more: `assets.index("file/board_minutes")` lists every one.



## Reading Them

ChartBook keeps these files as they are and does not read them. In this pipeline:

```python
from chartbook import assets

paths = assets.files("file/board_minutes")      # every file, sorted
table = assets.index("file/board_minutes")      # path, size_bytes, sha256: a LazyFrame
```

In a pipeline that depends on this one, name it `<dependency>:file/board_minutes`.


## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | File `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:file/board_minutes`, of pipeline `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019`     |
| Where                          | `_data/raw/board/*.pdf`                                                                 |
| Content                        | `sha256:e6c483590ac144a8665a3d09de17752efbf8f60bbe69b790eb227d1685472035` · 22,677,461 bytes · 203 files                                                               |
| Built by                       | `doit` in `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019`                                 |





## Files Manifest

| Name                           | Federal Reserve Board discount-rate minutes                                                                       |
|--------------------------------|--------------------------------------------------------------------------------------|
| Files ID                       | [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:file/board_minutes](../../files/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/board_minutes.md)                          |
| Description                    | Official PDFs used to reconstruct the Board discount-rate calendar from May 2001.                                                       |
| Sources                        | Federal Reserve Board                                              |
| Providers                      | Board of Governors of the Federal Reserve System                                            |
| Provider Links                 | https://www.federalreserve.gov/monetarypolicy/discountrate-archive.htm, https://www.federalreserve.gov/monetarypolicy/discount-rate-minutes.htm                                       |
| License                        | US federal government public information                                                           |
| Tags                           | Part C, Source                                                 |
| Path                           | `_data/raw/board/*.pdf`                                                    |
| Get the files                  | `chartbook path file/board_minutes`; in Python, `assets.files("file/board_minutes")`   |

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

