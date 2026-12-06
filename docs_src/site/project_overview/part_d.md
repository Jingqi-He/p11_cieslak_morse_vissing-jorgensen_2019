# Part D: market reversals and policy-rate changes

Part D replicates the paper's "Fed put" evidence: Figure 4 and Table IX of the
published version (Journal of Finance, 2019).

- **Figure 4.** After the market's worst weeks, stocks rebound on even-week
  days of the FOMC cycle but not on odd-week days. In 1994-2016 the
  lowest-quintile days average about 30 basis points on even-week days and
  about -5 on odd-week days.
- **Table IX.** Those even-week rebounds predict later cuts in the fed funds
  target. Each observation is one of the 120 scheduled meetings of 1994-2008.

## Method

- **Day grid.** Returns come from Ken French's daily factors on Part A's shared
  weekday grid, with holidays as zero-return days. Multi-day excess returns
  are buy-and-hold stock returns minus buy-and-hold T-bill returns.
- **Figure 4 sort.** Each weekday is sorted into quintiles of its excess return
  over days t-5 to t-1. The cutoffs are set over all days, without
  conditioning on cycle time.
- **Market declines (Table IX).** A day follows a decline if its look-back
  excess return is in the lowest quintile, under three definitions: the past
  week; the past week and month; or the past week, month and three months.
  A month is 22 weekdays and three months 65.
- **Table IX dependent variable.** The change in the fed funds target since the
  previous scheduled meeting, including any intermeeting moves. FRED dates
  changes by effective date, so each change is re-dated to its announcement.
- **Table IX return sum.** The daily excess returns on even-week decline days
  over the year before the meeting, excluding the meeting day itself.
- **Estimation.** Target changes are regressed on two of their own lags and on
  the return sum. t-statistics are Newey-West with 7 lags, as in the table
  note. The first 1994 meetings take their changes and lags from late 1993.

## Validation

Before publishing any output, the build compares the 1994-2016 replication
with the paper. The **Part D comparison with the published paper** dataframe
lists every check. Day counts and N must match exactly, and Figure 4,
the log decomposition and the Table VII counts must fall within predeclared
tolerances. The three Table IX coefficients on the return sum are reproduced
within about 0.02 of the published values.

## Updates

- **1994 to latest:** reruns the paper's procedure on the longer sample, with
  cutoffs re-estimated on it, as the paper sets them on its own full sample.
- **2017 to latest (Figure 4):** an out-of-sample test that keeps the
  1994-2016 cutoffs fixed.

The update also covers the three policy regimes the course asks about. These
are the zero lower bound (2008-2015 and 2020-2022, read from the target
itself), the press-conference era from April 2011, and the 2022-2023 hiking
cycle. All three sort with the fixed 1994-2016 cutoffs. See **Figure 4A by
policy regime** and **Part D summary by policy regime**.

Table IX is estimated for the press-conference era. It is not estimated at
the zero lower bound, where the target moved only on the way down and y is
zero at every other meeting, or in the hiking cycle, which has twelve
meetings. The summary page states the reason for each.

The meeting-level Table IX data document both event windows, meeting by
meeting.
