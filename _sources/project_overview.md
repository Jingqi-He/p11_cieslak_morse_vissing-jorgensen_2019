# Project overview

This project replicates and updates Cieslak, Morse, and Vissing-Jorgensen's
*Stock Returns over the FOMC Cycle*. The exhibits and their underlying data
are listed in Pipeline Charts and Pipeline Dataframes.

- **Part A** builds and validates the shared FOMC calendar and reproduces Figure 2.
- **Part B** reproduces Figure 1 and compares the U.S. equity excess-return
  profile in the original and post-2016 samples.
- **Part C** reproduces Tables 2 and 6 and updates the evidence on international
  equity returns and Federal Reserve Board discount-rate meetings.
- **Part D** reproduces Figure 4 and Table IX and compares return reversals and
  rate-change predictability across samples and policy regimes.
- **Size Extension** compares the even-minus-odd return spread for small and
  large U.S. stocks, with and without market-beta adjustment and week 0.

Start with **Part A calendar walkthrough** under Notebooks for the date
conventions and validation. The combined LaTeX report is generated at
`_output/part_c_report.pdf`. See the repository README for build instructions.

```{toctree}
:maxdepth: 1
project_overview/data_sources
project_overview/goals
project_overview/methodology
project_overview/part_d
```
