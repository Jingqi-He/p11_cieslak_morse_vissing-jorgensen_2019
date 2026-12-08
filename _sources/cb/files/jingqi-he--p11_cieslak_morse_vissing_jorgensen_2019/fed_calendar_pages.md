# Files: `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:file/fed_calendar_pages` - Federal Reserve source pages


```{raw} html
<p class="cb-freshness">Files updated <time class="cb-relative-time" datetime="2026-12-08T04:27:24+00:00" title="2026-12-08 04:27 UTC">2026-12-08</time></p>
```


Cached official HTML pages. The downloader records original URLs and SHA-256 hashes in _data/raw/source_manifest.json. Historical pages include extra calls, special sessions, and cancelled meetings; these must be classified before choosing cycle anchors.

## Files


**29 files**, 2.7 MB in all: 29 `.html`.

| File | Size |
|------|------|
| `1993.html` | 92.6 KB |
| `1994.html` | 91.3 KB |
| `1995.html` | 90.2 KB |
| `1996.html` | 89.0 KB |
| `1997.html` | 88.8 KB |
| `1998.html` | 90.0 KB |
| `1999.html` | 89.3 KB |
| `2000.html` | 89.4 KB |
| `2001.html` | 93.6 KB |
| `2002.html` | 90.7 KB |
| `2003.html` | 94.5 KB |
| `2004.html` | 90.1 KB |
| `2005.html` | 90.3 KB |
| `2006.html` | 90.0 KB |
| `2007.html` | 92.7 KB |
| `2008.html` | 97.8 KB |
| `2009.html` | 96.1 KB |
| `2010.html` | 94.1 KB |
| `2011.html` | 96.1 KB |
| `2012.html` | 96.0 KB |
| `2013.html` | 93.7 KB |
| `2014.html` | 94.0 KB |
| `2015.html` | 93.2 KB |
| `2016.html` | 93.8 KB |
| `2017.html` | 93.1 KB |
| `2018.html` | 93.6 KB |
| `2019.html` | 95.2 KB |
| `2020.html` | 96.4 KB |
| `calendars.html` | 162.5 KB |



## Preview

The first lines of `1993.html`:

```text
<!doctype html>
<html lang="en" class="no-js">
    <head>
        <meta charset="utf-8">
        <meta http-equiv="X-UA-Compatible" content="IE=edge"/>
        <meta name="viewport" content="width=device-width, initial-scale=1.0, minimum-scale=1.0 maximum-scale=1.6, user-scalable=1"/>
        <meta name="keywords" content="Board of Governors of the Federal Reserve System, Federal Reserve Board of Governors, Federal Reserve Board, Federal Reserve" />
        <meta name="description" content="The Federal Reserve Board of Governors in Washington DC." />
        <meta property="og:type" content="article" /> 
        <meta property="og:title" content="1993"/>    
        <meta property="og:image" content="https://www.federalreserve.gov/images/social-media/social-default-image-opengraph.jpg" />
        <meta property="og:image:alt" content="Board of Governors of the Federal Reserve System" />
        <meta property="og:description" content="The Federal Reserve Board of Governors in Washington DC."/>
        <meta property="og:url" content="https://www.federalreserve.gov/monetarypolicy/fomchistorical1993.htm" />
        <meta name="twitter:card" content="summary" />    
        <meta name="twitter:title" content="1993" />
        <meta name="twitter:image" content="https://www.federalreserve.gov/images/social-media/social-default-image-twitter.jpg" />
        <meta name="twitter:image:alt" content="Board of Governors of the Federal Reserve System" />
        <meta name="twitter:description" content="The Federal Reserve Board of Governors in Washington DC." />
        
        <title>The Fed - 1993</title>
        
        <link href="/css/bootstrap.css" rel="stylesheet" type="text/css">
        <link href="/css/bluesteel-theme.css" rel="stylesheet" type="text/css">
        <link rel="stylesheet" href="/assets/main.css">
        <script src="/assets/main.js" defer type="module"></script>
        <script src="/js/modernizr-latest.js" type="text/javascript"></script>
        <link href="/css/icons.data.svg.css" rel="stylesheet">           
        <script src="/js/angular.min.js" type="text/javascript"></script>
        <script src="/js/app.js" type="text/javascript"></script>
        
        <!-- For Linear Gradients in IE9 or greater -->
        <!--[if gte IE 9]>
            <style type="text/css">
              .gradient {
                 filter: none;
              }
            </style>
        <![endif]-->

…
```


## Reading Them

ChartBook keeps these files as they are and does not read them. In this pipeline:

```python
from chartbook import assets

paths = assets.files("file/fed_calendar_pages")      # every file, sorted
table = assets.index("file/fed_calendar_pages")      # path, size_bytes, sha256: a LazyFrame
```

In a pipeline that depends on this one, name it `<dependency>:file/fed_calendar_pages`.


## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | File `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:file/fed_calendar_pages`, of pipeline `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019`     |
| Where                          | `_data/raw/fed/*.html`                                                                 |
| Content                        | `sha256:ee51276199966e697d0f919ad4eed5e630b5d87c973b177efb7baebed40c756b` · 2,824,579 bytes · 29 files                                                               |
| Built by                       | `doit` in `jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019`                                 |





## Files Manifest

| Name                           | Federal Reserve source pages                                                                       |
|--------------------------------|--------------------------------------------------------------------------------------|
| Files ID                       | [jingqi-he/p11_cieslak_morse_vissing_jorgensen_2019:file/fed_calendar_pages](../../files/jingqi-he--p11_cieslak_morse_vissing_jorgensen_2019/fed_calendar_pages.md)                          |
| Description                    | Official public source snapshots for calendar construction.                                                       |
| Sources                        | Federal Reserve Board official meeting records                                              |
| Providers                      | Board of Governors of the Federal Reserve System                                            |
| Provider Links                 | https://www.federalreserve.gov/monetarypolicy/fomc_historical.htm, https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm                                       |
| License                        | US federal government public information                                                           |
| Tags                           | Part A, Raw Source, Federal Reserve                                                 |
| Path                           | `_data/raw/fed/*.html`                                                    |
| Get the files                  | `chartbook path file/fed_calendar_pages`; in Python, `assets.files("file/fed_calendar_pages")`   |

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

