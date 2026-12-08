# PR 1 review follow-up

The original PR page shows successful push and pull-request calendar CI jobs.
The failing check is the Sourcery security review. The review's findings were
checked against the code and targeted regression cases before making changes.

| Finding | Assessment and resulting change |
|---|---|
| Clean builds skip prerequisite tasks | Not reproduced: doit infers task dependencies from matching file dependencies and targets, and the original cold build passed. Explicit task dependencies now make the intended producer chain visible. |
| Polars is not declared | The pinned ChartBook already requires Polars transitively. Polars is now pinned directly because the retained misc-tools module imports it directly. |
| Environment BASE_DIR leaves stale path defaults | Confirmed. Resolve the effective root before deriving defaults and relative overrides. Added isolated configuration regressions. |
| Next-year scheduled context is missing | Confirmed boundary weakness. Source loading now includes both adjacent years. A synthetic early-January meeting verifies negative labels at the preceding year-end. |
| Concurrent refreshes share one temporary path | Confirmed. Source and manifest writes now use unique sibling temporary files and atomic replacement. A synchronized two-writer test verifies this. |
| dodo.py edits do not invalidate artifacts | Confirmed. All producer tasks now include dodo.py in their file dependencies. |
| An interrupted write can mix CSV and Parquet generations | Confirmed. Stage all formats before publication. Staging failure preserves the old formats; publication failure removes incomplete outputs. Fault-injection tests cover both paths. |
| A later configured start retains surplus modern years | Confirmed in the event loader. Pass both lower and upper bounds derived from the configured sample and its adjacent-year context. |
| Dynamic subprocess command in the site builder | No shell injection path was identified: the previous code used an argument list without a shell and an interpreter-local executable, not external input. It is now replaced with the pinned ChartBook Python entry point and literal arguments, removing the executable-selection surface entirely. |

The subprocess assessment follows the [Python security guidance](https://docs.python.org/3/library/subprocess.html#security-considerations).
Do not apply shell quoting to list arguments as a substitute for analysing data flow.

These changes preserve the original acceptance thresholds: zero label errors and
zero unmatched dates. The default original sample still reconciles all 6,000
weekdays exactly and retains 5,997 analysis days. Validation remains specifically
for the full 1994-2016 replication window; narrower downstream analysis samples
should filter the shared calendar after that validation.

Run `python -m doit part_a_data` to build and test data/exhibits; run `python -m
doit` for the report, executed notebook and ChartBook site as well. Local results
are recorded in the generated test XML and validation summary. Remote checks and
the teammate review must run again after this follow-up is pushed to the same PR.

# PR 4 review follow-up (Part D)

Each Sourcery finding was checked against the code. Confirmed findings were
fixed with a regression test. The others are explained below. All findings were
rated medium; none affected the replicated numbers.

| Finding | Assessment and resulting change |
|---|---|
| Missing weekdays are treated as holidays (`reversals.py`) | Confirmed. Before Part A's calendar starts, a missing factor return was assumed to be a holiday and set to zero. Closures there now come from the same NYSE calendar Part A uses (`pandas-market-calendars`), and a missing return on an NYSE trading day stops the build. The 1992-1993 factor file matches the NYSE sessions exactly, so results are unchanged. Tests cover a 1993 Thanksgiving closure and a missing trading day. |
| Calendar refresh aborts Part D (`build_part_d.py`) | Confirmed. The build fails closed, so it could not publish wrong outputs, but a concurrent `calendar_clean` could make it fail spuriously. `read_inputs` now reads the daily calendar, the meeting events and the target under the `clean/.publish.lock` that Part A's publisher holds. A two-thread test verifies that the reader waits while a publication holds the lock. |
| Raw series no longer match the clean target (`pull_fed_funds_target.py`) | Confirmed. The pull now downloads and parses all three series and builds the target before writing anything. The raw CSVs are then published together with `publish_staged_files`, followed by the clean target and its manifest (see the teammate follow-up below). A test makes the third download fail and checks that the previous raw and clean files are unchanged. |
| Transient FRED errors abort updates | Confirmed. Downloads use a session with bounded retries and backoff, the same pattern as `pull_fomc_sources.py`, extended to 429 and 5xx responses. A test checks the retry configuration. |
| Fed target cache stops updating (`dodo.py`) | Confirmed as a documentation gap. The cache is intentional, because silently re-pulling would change Table 9 between runs. The refresh path is now `doit forget part_d_target` followed by `doit part_d`; this sequence was verified to re-pull and then rebuild. A manifest, `clean/fed_funds_target_manifest.json`, records the pull time, the target's coverage and the raw checksums. A test checks that the target task feeds `part_d`. |
| Updated thresholds shift over time | Not changed; documented instead. The 1994-latest updates deliberately rerun the paper's procedure, which sets quintile cutoffs over the full sample, on the longer sample. The 2017-latest out-of-sample test keeps the 1994-2016 cutoffs fixed. The README previously described only the latter, which explains the reading; it now describes both, and `part_d_sample_windows.csv` records the cutoffs each output used. |
| Older results replace newer outputs | Not changed. This concerns the shared `atomic_io` helpers that every part publishes through. doit runs this project's tasks one at a time against a single dependency database, and the publication lock already serializes writers. Generation checks would change the shared contract for all parts, so they belong in a separate PR if the team wants them. |
| Outputs remain from mixed generations after abrupt termination | Not changed. Publication uses the shared `publish_staged_files`, which rolls back on any exception; PR 1 adopted that design. A hard kill can still interrupt it, but doit records a task as up to date only after success, so the next `doit part_d` republishes the complete set. A directory-swap scheme would rely on symlink behaviour that is not portable to Windows, which the project supports. |

## Teammate review follow-up

| Finding | Assessment and resulting change |
|---|---|
| Table 9 treats meetings beyond the FRED data as zero rate changes | Confirmed and reproduced. With a target cache ending 2008-02-01, a 2008-03-01 meeting took the forward-filled old level and got `y = 0.0`. Meetings are chosen from the stock and calendar coverage, so an old FRED cache would put such meetings into the update regression. `meeting_target_changes` now leaves a meeting's level missing unless the target is observed at least three days past it, the same window used to align announcements. Such meetings, and the lags that depend on them, drop out. `part_d_sample_windows.csv` reports the target's coverage and how many meetings were usable. Tests cover meetings after the cache, the three-day window, the regression count, and a full build with an old cache. Results for the original samples are unchanged. |
| A FRED refresh can leave two versions | Confirmed. The raw CSVs and the manifest were published in one step and the clean target in another, so a failure in the second step left a manifest describing data the target was not built from. The manifest now sits next to the target in `clean/` and is published with it in a single `publish_staged_files` call, so the target and its description always change together. The raw archives are still published first. If the second step fails, their checksums no longer match the manifest, which flags the incomplete refresh. A new test makes the second step fail and checks that the previous target and manifest remain as a matched pair. |

## Second Sourcery review

| Finding | Assessment and resulting change |
|---|---|
| Raw and clean vintages diverge | Addressed by the teammate follow-up above: the target and the manifest describing it are now one publication. Raw archives are published first, and the manifest's checksums identify an interrupted refresh. |
| Bad FRED values become stale rates | Confirmed. `parse_fred_csv` coerced any non-numeric value to missing and dropped it, so the previous rate was carried over a real change. Only FRED's "." marker (or a blank) is now treated as missing; anything else raises with the offending value and date. Tested. |
| Empty range data hides later changes | Confirmed. `build_target_series` now rejects an empty series and a gap between the end of the point target and the start of the range. The pull also rejects a target ending more than 31 days before the pull. Nothing is written in either case. Even before this fix, such a target could not create zero changes, because of the coverage rule above; it would only have shortened the update sample. Tested. |
| Mismatched dates produce partial results (`fed_funds_futures.expected_change`) | Confirmed. Unpaired base and end dates now raise. Tested. |
| Month-end surprises disappear (`kuttner_surprise`) | Confirmed. A late-month announcement measured on the next month's first trading day now compares that day's `r1` with the previous day's `r2`, which is the same contract month across the roll. Earlier announcements still cannot cross a month boundary and stay NaN. Tested. |
| Part D outputs mix generations | Not changed, for the reasons given for the same finding in the first review: shared publication contract, rollback on exceptions, and rebuild on the next `doit part_d`. |
| Older builds overwrite newer outputs | Not changed, as for the first review's "older results replace newer outputs". |
| Concurrent clean breaks input reads | Confirmed. `doit clean part_d_target` removed the target without the lock that `read_inputs` holds. The task now cleans with `clean_part_d_target`, which takes `clean/.publish.lock` first. Tested with a held lock. |
| Lock test can pass without checking | Confirmed. Both lock tests now wait for a handshake: the thread signals when it starts acquiring the lock, and only then does the test check that it stays blocked. |

Run `python -m doit part_d` to rebuild and recheck Part D. The full test suite
still passes with the pinned requirements.

# PR 8 review follow-up (Part D)

PR 8 makes the working paper's Table 9 the primary replication target, writes
the update findings into the report, and adds a Part D appendix to the PDF.

| Finding | Assessment and resulting change |
|---|---|
| Press-era regression uses the wrong sample history (`build_part_d.py`) | Intentional, now explicit, documented and tested. The working paper drops the first three meetings only because its data begin in 1994. The press-conference era starts mid-history, so its first meetings take their changes and lags from the meetings just before April 2011 instead of discarding three real observations. `REGIME_TABLE9_HISTORY` now passes this rule explicitly. The appendix caption and the README state it, and a test checks that the era's first meetings keep their changes and lags. |
| Older report overwrites newer report (`dodo.py`, `compile_report`) | Not changed in this PR. This concerns the shared report compiler, not Part D. doit runs the project's tasks one at a time, as discussed for the same class of finding in PR 4. |
| Figure 1 metadata promises absent intervals (`chartbook.toml`) | Not Part D. The Figure 1 entry belongs to Part B and is flagged to its owner; this PR does not edit it. |
| Four threads on `dodo.py` and `README.md` | Raised on the intermediate commit 92a0b1f, before `main` was merged into the branch. They are resolved by the merge in 1cd7376, so the branch now differs from `main` only by the Part D changes. |

Run `python -m doit part_d` to rebuild and recheck Part D.
