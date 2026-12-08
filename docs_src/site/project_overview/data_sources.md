# Data sources

- [Federal Reserve historical meeting records](https://www.federalreserve.gov/monetarypolicy/fomc_historical.htm): event headings, dates, types and original labels through 2020.
- [Federal Reserve meeting calendars](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm): later meeting dates and upcoming scheduled context.
- [Published replication supplement](https://onlinelibrary.wiley.com/doi/10.1111/jofi.12818): calendar-only projection of the authors' meeting flags and separately implemented Stata cycle-label rules. Hashes and original grid coverage are recorded in `data_manual/author_reference_provenance.json`.
- [September 15, 2003 agenda](https://www.federalreserve.gov/monetarypolicy/files/FOMC20030915Agenda.pdf): independent evidence for treating the communications-practices session separately from the next day's policy decision.
- NYSE session calendar from the pinned `pandas-market-calendars` package: weekday closures. The cycle clock still counts these days.

- [Federal Reserve Board discount-rate meeting minutes](https://www.federalreserve.gov/monetarypolicy/discount-rate-minutes.htm): reconstruct the standalone Board meeting dates for the Table 6 update.
- [Kenneth French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html): daily U.S. market excess returns and risk-free rates for Figures 1 and 4 and Tables 6 and IX, and daily value-weighted size portfolios for the extension.
- [WRDS Datastream](https://wrds-www.wharton.upenn.edu/pages/get-data/): USD FTSE developed ex-U.S. and emerging-market index levels for the Table 2 update. The original Table 2 replication uses the authors' MSCI returns.
- [FRED federal funds target series](https://fred.stlouisfed.org/series/DFEDTAR): the historical point target and target range limits ([upper](https://fred.stlouisfed.org/series/DFEDTARU), [lower](https://fred.stlouisfed.org/series/DFEDTARL)) for Part D.

The author reference does not feed the production calendar. The full replication
input and its market/vendor series are not included in the repository or site.
