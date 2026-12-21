# T-010: Full test run and defects

- **Status:** done
- **Owner:** QA Engineer
- **Stage:** 1
- **Major component:** no

## Objective
Proof that the submission works, with every defect found, fixed and tested again.

## Requirements
FR-042, TRD 11.5, TRD 15, NFR-001, NFR-002

## Dependencies
T-006, T-009.

## Expected deliverables
- `docs/testing/TEST_EXECUTION_REPORT.md`
- The HTML report in `tests/reports/` (not committed)
- One file per defect in `docs/testing/defects/`, named `DEF-001.md`, `DEF-002.md` and so on, so that defects are not confused with decisions (D-01)

## Acceptance criteria
- [ ] The execution report gives the date, commit, library and browser versions, and the result of each of the 15 test cases and the four extra checks.
- [ ] TC-03 passes three times in a row. The output of all three runs is in the execution report.
- [ ] The final full run has no failed or skipped tests.
- [ ] Each defect file has a severity, steps, expected and actual results, owner and status. Every fixed defect has a retest result.
- [ ] With real data loaded, all five indicators and the main flow work in the app, with a screenshot of each page in the handoff.
- [ ] On the full real data, Market Overview loads within 3 seconds and each Analytics Service function takes less than 2 seconds, with the measured times recorded.

---

## Proposed implementation
*(Implementer, for major components.)* Approach, files, risks, and changes suggested to the acceptance criteria.
**Approved by the user:** no

## Handoff
**2026-12-21, final run (the conditions in the Review below).** `docs/testing/TEST_EXECUTION_REPORT.md` has a new section 11. Sections 1 to 10 are kept as they were.

| Review condition | Done |
|---|---|
| T-007, T-008, T-009 have a QA verdict of pass | Yes. T-003 and T-004 were checked too. All five are `in-review`. Their QA tables are in their task files. |
| DEF-001 fixed, retested, `closed` | Yes (DEF-001 "Retest", report section 10) |
| One more final full run on the code after every fix, with no warning from project code; then TC-03 three times | Yes, see below. The SHA-256 of all 44 code, configuration and data files was the same from the start of the QA checks to the final run. |
| Defects from QA of T-007, T-008, T-009 | None found |

| Command | Result |
|---|---|
| `python -m pytest` (final full run, 00:43:21 to 00:44:58 UTC) | `174 passed in 95.74s (0:01:35)`, exit code 0, 0 failed, 0 skipped, 0 errors, no warnings summary |
| `python -m pytest tests/e2e`, three times in a row | `1 passed in 10.69s`, `1 passed in 10.79s`, `1 passed in 10.97s` |

- `tests/reports/report.html` is from the final full run: "174 tests took 00:01:36.", with 174 results `Passed`. It was copied aside and put back after the three e2e runs, because each run rewrites it.
- Data checked read-only before and after:
  - `oil_stock_test` `679|e6759719...`
  - `oil_stock` `12568|8deef3a2...`
  - both the same before and after; the container was not restarted
- The real-data check and the speed check were not repeated, as the Review allows.
- **Left running:** only the database container, `healthy`.

---

**State on 2026-12-21, first run: the official run is done, and every case passed.** No code outside `docs/testing/` was changed.

**Files**
- `docs/testing/TEST_EXECUTION_REPORT.md`: versions, all results, the three TC-03 outputs, the real-data check, timings, the TC-10 step 5 decision, and what was not covered
- `docs/testing/TEST_CASES.md`: every status changed from "Not run" to "Pass, 2026-12-21"
- `docs/testing/TEST_STRATEGY.md`: status line
- `docs/testing/defects/DEF-001.md`
- `docs/testing/screenshots/real-data-market-overview.png`, `real-data-price-comparison.png`, `real-data-correlation-analysis.png`. *Note added 2026-12-21 (D-23):* these show real index values, so they were removed from Git after commit `b242228` and are kept locally, not in the repository.
- `tests/reports/report.html` (from the final full run, not committed)

**Commands run** (all with `.venv\Scripts\python.exe`, database `127.0.0.1:5434`)

| Command | Result |
|---|---|
| `python -m pytest -rA -W default` | `174 passed, 1 warning in 99.58s` |
| `python -m pytest tests/e2e`, three times in a row | `1 passed in 10.96s`, `1 passed in 10.85s`, `1 passed in 10.74s` |
| App on 8501 with real data, no `APP_TODAY`, Selenium check of all three pages | 58 of 58 checks passed (run twice) |
| Speed, nothing else running | Service functions: max 0.116 s. Market Overview: 0.564 to 0.695 s over 6 loads. |
| `docker compose stop db`, check the app, `docker compose up -d --wait db`, check again | Clear message without details, then data again without restarting the app |
| `python -m pytest` (final full run) | `174 passed, 1 warning in 95.68s (0:01:35)` |

**TC-10 step 5:** not restored. The reasons are in the execution report, section 3. A recovery check was instead run once by hand on the real data.

**Defects:** DEF-001 (low, Financial Analyst, open): the pandas warning at `analytics/service.py:81`. It changes no result.

**Left running:** only the database container, which is healthy. The app on 8501 and every browser and driver I started are stopped. `oil_stock` still has 12568 rows, and its last run is `success`. `oil_stock_test` has the 679 seeded rows.

**Not run:** a run on a clean clone of a commit (the working tree is uncommitted); the README setup by another person (T-011); other browsers.

## QA verification
*(QA Engineer.)* This task belongs to the QA Engineer, so this table is the evidence for the Project Manager's review.

| Criterion | Result | Command and evidence |
|---|---|---|
| Execution report: date, commit, library and browser versions, result of the 15 cases and the four extra checks | Pass | `docs/testing/TEST_EXECUTION_REPORT.md`, sections 1 and 3. Commit `9829587f25f581ec8ee5e46d2d482a60cea7fae5`, noted as an uncommitted working tree. Python 3.11.5, pytest 9.2.0, selenium 4.55.0, streamlit 1.68.0, plotly 7.2.0, pandas 3.1.2, psycopg 3.3.10, PostgreSQL 17.12, Chrome and ChromeDriver 159.0.8154.112. |
| TC-03 passes three times in a row, output of all three in the report | Pass | Final run: `python -m pytest tests/e2e` x3 at 00:44:58, 00:45:09 and 00:45:21 UTC: `1 passed` each time (10.69 s, 10.79 s, 10.97 s). Full outputs in report section 11. The first run (10.96, 10.85, 10.74 s) is in section 4. |
| Final full run has no failed or skipped tests | Pass | Final run on the code after every fix: `python -m pytest`: `174 passed in 95.74s (0:01:35)`, exit code 0, 0 failed, 0 skipped, 0 errors, no warnings summary, no failure screenshot (report section 11). The first run had `174 passed, 1 warning` (DEF-001). |
| Each defect file has severity, steps, expected, actual, owner, status; every fixed defect has a retest | Pass | `DEF-001.md` has severity, steps, expected, actual, evidence, owner and status. It is fixed, and its "Retest" section records the commands, the results and the date (2026-12-21). Status `Closed`. No other defect was raised. |
| Real data: five indicators and the main flow work, with a screenshot of each page | Pass | Section 5 of the report: all five indicators match values calculated with SQL. The flow with Brent and S&P 500 from 2026-01-02 to 2026-12-18 gives the summary, changes, coefficient `-0.29`, details and a chart of 2 x 237 points. On Correlation Analysis the matrix and the windows 30, 60 and 90 work. There are three screenshots in `docs/testing/screenshots/`. |
| Real data: Market Overview within 3 s, each service function under 2 s, times recorded | Pass | Section 6: Market Overview loaded in 0.564 to 0.695 s (median 0.628 s, 6 loads). The slowest service call was `compare_prices` for all five over 2017-01-01 to today, at most 0.116 s in 5 calls. Measured again in the QA checks of T-007 and T-008: service functions at most 0.138 s; Market Overview 0.53 to 1.64 s. |

**Verdict:** pass. The rows on the final run and on the defects were updated on 2026-12-21 for the final run; the other rows are from the first run.

## Review
*(Project Manager.)* Reviewed on 2026-12-21.

**Verdict: the run of 2026-12-21 is valid and every criterion has evidence. Not set to `done` yet. Status `blocked` until the conditions below are met.**

**What I read:** this file, `docs/testing/TEST_EXECUTION_REPORT.md`, `docs/testing/TEST_CASES.md` (TC-10, TC-15 and the status lines), `docs/testing/defects/DEF-001.md`, and the screenshot `real-data-market-overview.png`, which shows the same values as section 5 of the report. `tests/reports/report.html` exists and Git ignores it. A separate full run on 2026-12-21 gave `174 passed, 1 warning in 96.35s`.

| Criterion | Evidence | Accepted |
|---|---|---|
| 1. Report: date, commit, versions, 15 cases and 4 extra checks | Report sections 1 and 3. The report says plainly that the working tree is not committed. | yes |
| 2. TC-03 three times in a row | Section 4: three complete outputs, `1 passed` each time | yes |
| 3. Final full run with no failed or skipped tests | `174 passed, 1 warning`, 0 failed, 0 skipped, 0 errors. The warning is DEF-001. | yes, for the code as it was then |
| 4. Defect files | `DEF-001.md` has severity, steps, expected, actual, owner and status. No defect is fixed yet, so none needs a retest. | yes |
| 5. Real data, five indicators and main flow, a screenshot of each page | Section 5: 58 of 58 checks, with expected values calculated from SQL and not from the app. There are three screenshots. | yes |
| 6. Speed | Section 6: Market Overview takes at most 0.695 s (limit 3 s). The slowest service call is 0.116 s (limit 2 s). | yes |

**Why it is not `done` yet**
1. **Dependencies are not finished.** T-010 depends on T-009, and T-009 on T-007 and T-008. All three still have an empty QA verification and no review. Their own criteria have not been checked, for example T-009's "no `time.sleep`" and "a failed Selenium test saves a screenshot", and T-007's open database checks. T-010 is the acceptance run of the whole submission, so it can close only after the parts it ran have passed their own checks.
2. **The code is still changing.** DEF-001 is being fixed in `analytics/service.py`, and `compare_prices` is part of TC-03. After that change, the run of 2026-12-21 is no longer the final run.

**To close T-010 (QA Engineer)**
- [ ] T-007, T-008 and T-009 each have a QA verdict of pass and a review.
- [ ] DEF-001: the owner records the fix. QA retests it with the command in the defect file and with `python -m pytest -W error::DeprecationWarning tests/unit tests/integration`, and writes the result and the date under "Retest". The status becomes `closed`.
- [ ] One more final full run, `python -m pytest`, on the code after every fix: 0 failed, 0 skipped, and no warning from project code. Then `python -m pytest tests/e2e` three times in a row. Add both to the execution report as a new section, and keep the run of 2026-12-21 as it is.
- [ ] If QA in T-007, T-008 or T-009 finds a defect, it gets its own `DEF-xxx.md` and is retested before that final run.

The real-data check (section 5) and the speed check (section 6) do not need repeating unless `app/` or the queries in `analytics/service.py` change for a reason other than DEF-001.

**Decisions on the open points** (in `docs/REQUIREMENTS_REVIEW.md`)
- TC-10 step 5: no new test case (D-22). The manual recovery check in report section 7 stays as supporting evidence, not as a test case.
- The 15 cases are unchanged, and TC-10 still covers NFR-014 completely.

**Scope and stack:** no code outside `docs/testing/` was changed. Only approved tools were used. The temporary scripts and plugins stayed outside the project.

---

**Second review, 2026-12-21, after the final run. Verdict: done.**

**What I read:** the Handoff "final run" part above, `docs/testing/TEST_EXECUTION_REPORT.md` section 11 (and section 10 for the retest), `docs/testing/defects/DEF-001.md`, `pytest.ini`, and `analytics/service.py` line 81. A separate `python -m pytest tests/e2e` after QA's final run gave `1 passed in 10.63s`.

| Condition from the first review | Evidence | Met |
|---|---|---|
| T-007, T-008 and T-009 have a QA verdict of pass and a review | QA verdicts pass in all three. Reviewed today; all three are `done`. | yes |
| DEF-001 fixed, retested with the commands asked for, dated, `closed` | DEF-001 "Fix" and "Retest": `sort=True` at line 81; `-W error::DeprecationWarning tests/unit tests/integration` gave `163 passed`; the defect's own step shows no warning; a negative control shows the old call would have failed; status `Closed`, 2026-12-21. `pytest.ini` now turns project deprecations into failures. | yes |
| One more final full run on the code after every fix, no warning from project code; then TC-03 three times; kept as a new section | Section 11, F2: `174 passed in 95.74s`, 0 failed, 0 skipped, 0 errors, no warnings summary. F3 to F5: `1 passed` three times, full outputs included. Sections 1 to 10 unchanged. The SHA-256 of the 44 code, configuration and data files was the same from the start of the QA checks to the run, so the run covers exactly the code that was reviewed. | yes |
| Defects from QA of T-007 to T-009 retested before the run | None was found | yes |

**The six criteria, for the final code:** criteria 1, 2, 3 and 4 are now met by section 11 and DEF-001, not only by the first run. Criteria 5 and 6 (real data, speed) were not repeated, as the first review allowed: the only change since then is DEF-001, which does not touch the queries or `app/`, and the QA checks of T-007 and T-008 measured speed again on the same code (service at most 0.138 s, Market Overview at most 1.64 s).

**Not covered, and where it goes**
- No run from a clean clone of a commit: the working tree is still uncommitted. This becomes part of T-011, whose README check starts from a fresh clone.
- Chrome only. The README must say so.
- `docker compose up` on an empty volume has not been run (T-005 follow-up). T-011's fresh-clone check must include it.

**Follow-ups (do not block this task):** none of its own. The busy wait in `tests/conftest.py` is a T-009 follow-up, deferred until after the submission so that this run stays the final one.
