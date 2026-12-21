# Roadmap

Last updated 2026-12-21.

## Goal
The course requires a **Selenium project before finals**: a test strategy, test cases, and an automation script that tests the project's sequence flow. Using our own project is allowed, and it needs a UI.

On 2026-12-21 the user split the work into two stages. **Stage 1 is what gets submitted. Do not start Stage 2 until Stage 1 is done and the user says so.**

Later on 2026-12-21 the user declared Stage 1 complete and started **Stage 2a** on `main`: three new pages and four new instruments (D-26). Kafka, dbt, Airflow and Dubai crude stay closed. Every Stage 2a change must keep the submission working.

## Where the project stands
**Stage 1 is complete (2026-12-21, confirmed by the user). Stage 2a is planned, not started (see below).** The database, the loader, the Analytics Service, the three pages, all tests and the README exist. PostgreSQL runs in Docker. `oil_stock` holds 12568 real prices from FRED and EIA (2017-01-03 to 2026-12-18). The final full run on the code after every fix: 174 passed, 0 failed, 0 skipped, no warnings ([execution report, section 11](testing/TEST_EXECUTION_REPORT.md)). TC-03 passed three times in a row. Someone who did not write the README followed it from a fresh clone to a running app and a passing test run (T-011). T-001 to T-011 are done.

**Committed:** `b242228` and `d12ff67` on `main` (pushed). **Not committed yet:** `README.md`, DEF-002 to DEF-005, and the latest changes to `REQUIREMENTS_REVIEW.md`, this file and the T-011 task file. A clone of `origin/main` has no README until they are committed, and the user decides when. Only documents changed after the final run, so the run stands.

**Data in Git:** no real S&P 500, NASDAQ or VIX values or screenshots of them (D-23). A few public-domain EIA oil prices are allowed (D-24), and so are figures calculated from real index data (D-25). The three real-data screenshots are kept locally for the defence.

**Defects:** none open. [DEF-001](testing/defects/DEF-001.md) (low, a pandas deprecation warning), [DEF-002](testing/defects/DEF-002.md) (medium, the README install could reach the system Python), [DEF-003](testing/defects/DEF-003.md) (low, licence wording), [DEF-004](testing/defects/DEF-004.md) (low, Streamlit notice) and [DEF-005](testing/defects/DEF-005.md) (low, long folder path) were all fixed, retested and closed on 2026-12-21.

## Stage 1: the submission
FRED and EIA → Python loader → PostgreSQL → Streamlit (three pages) ← Selenium and PyTest

| ID | Task | Owner | Depends on | Status |
|---|---|---|---|---|
| T-001 | Project repository, keys in `.env`, `.env.example`, pinned dependencies | Data Engineer | | done (2026-12-21) |
| T-002 | `CONTRACTS.md`: tables, Analytics Service functions, widget keys. Follows `SEQUENCE_FLOW.md`, which the user approved on 2026-12-21. | Project Manager | | done (2026-12-21) |
| T-003 | `METRICS.md`: returns, correlation, rolling correlation, with worked examples | Financial Analyst | | done (2026-12-21) |
| T-004 | Test Strategy and the 15 Test Cases in `SEQUENCE_FLOW.md` | QA Engineer | T-002, T-003 | done (2026-12-21) |
| T-005 | PostgreSQL in Docker Compose, schema, and a fixed test dataset | Data Engineer | T-001, T-002, T-003 | done (2026-12-21) |
| T-006 | Loader for FRED and EIA, safe to run twice | Data Engineer | T-005 | done (2026-12-21) |
| T-007 | `analytics/` (the Analytics Service): database reads, returns, correlation, rolling correlation, with unit tests | Financial Analyst | T-003, T-005 | done (2026-12-21) |
| T-008 | Streamlit: Market Overview, Price Comparison, Correlation Analysis | Frontend Developer | T-005, T-007 | done (2026-12-21) |
| T-009 | Selenium and PyTest scripts for the sequence flow and the test cases | QA Engineer | T-004, T-006, T-007, T-008 | done (2026-12-21) |
| T-010 | Full run, HTML report, defects fixed and retested | QA Engineer | T-006, T-009 | done (2026-12-21) |
| T-011 | README with setup and demo steps, final review | Project Manager | T-010 | done (2026-12-21) |

Each task has a file in `docs/tasks/` with its acceptance criteria. T-002 got one on 2026-12-21 so that its QA check had a place to be recorded.

### Sequence flow
The diagram, the test cases and the link between them are in `docs/SEQUENCE_FLOW.md`. TC-03 is the main flow.

Tests run on the fixed dataset, never on live APIs, so a demo does not depend on the internet.

### Stage 1 is done when
- [x] The Test Strategy and 15 Test Cases are written, and each case links to a requirement. Evidence: [TEST_STRATEGY.md](testing/TEST_STRATEGY.md), [TEST_CASES.md](testing/TEST_CASES.md), T-004 review.
- [x] One command runs the Selenium suite and produces a report with pass and fail results. Evidence: `python -m pytest` writes `tests/reports/report.html`; [execution report, section 11](testing/TEST_EXECUTION_REPORT.md), T-009 and T-010 reviews.
- [x] The sequence flow passes three times in a row. Evidence: [execution report, sections 4 and 11](testing/TEST_EXECUTION_REPORT.md).
- [x] The app works with real FRED and EIA data. Evidence: [execution report, section 5](testing/TEST_EXECUTION_REPORT.md), T-006 and T-010 reviews. The three `real-data-*.png` screenshots show real index values, so they are kept locally for the defence, not in the repository (D-23).
- [x] Another person can start the app and run the tests from the README. Evidence: [T-011, QA verification](tasks/T-011-readme-and-final-review.md#qa-verification) (fresh-clone check and retests, 2026-12-21).

Items 1 to 4 were ticked on 2026-12-21 in the T-010 review. Item 5 was ticked by the QA Engineer after the T-011 retest passed. In the T-011 review every link in this file was checked again: 9 of 9 resolve.

### Follow-ups after Stage 1
Found in the Stage 1 reviews. None blocks the submission, and none should be done before it: a change to code or tests after the final run means repeating the final run.

| From | Follow-up | Owner |
|---|---|---|
| T-009 | `tests/conftest.py` lines 117 to 119 wait for a port to close in a loop with no pause, for up to 15 s. Add a short pause to the condition loop, and say in the test strategy that this is allowed. | QA Engineer |
| T-007 | A query that hangs after connecting has no time limit. Consider a statement timeout. | Financial Analyst |
| T-008 | `app/formatting.py` has no unit tests; the formats are checked only in the browser. | Frontend Developer |
| T-011 | The README was tried only in Windows PowerShell. Try the Command Prompt route (`activate.bat`) once. | QA Engineer |
| T-011 | Consider `--server.headless true` in the README start command, which hides the optional Streamlit notice (DEF-004). It changes the command in `CONTRACTS.md` section 7. | Frontend Developer, Project Manager |
| T-011 | D-24 rests on EIA's copyright and reuse notice, which was not opened. Confirm it once. | Project Manager |

## Stage 2a: three pages and four instruments
**Planned on 2026-12-21. Not started.** Decided by the user: D-26 to D-30. Built directly on `main`.

FRED and EIA → Python loader (9 instruments) → PostgreSQL → Streamlit (six pages) ← Selenium and PyTest

**Scope:** Volatility, Data Pipeline Monitoring (from `meta.pipeline_runs`, no Airflow) and Oil Impact (lead-lag and large oil moves, a scope addition by the user, D-29). Dow Jones, Nikkei 225, the US 10-year Treasury yield and the US dollar index (broad), all from FRED (D-30). Still closed: Kafka, dbt, Airflow, Dubai crude.

**Proposed contract:** [`CONTRACTS.md` section 8](CONTRACTS.md#8-proposed-for-stage-2a-not-in-force), not in force until T-302. Symbols and order: [ADR-001](adr/ADR-001-instrument-symbols-and-order.md).

| ID | Task | Owner | Depends on | Major component | Status |
|---|---|---|---|---|---|
| [T-300](tasks/T-300-stage-1-baseline.md) | Stage 1 baseline: decide on the uncommitted code draft, 174 passing, commit and tag | QA Engineer (owners restore their files) | user's answer to D-37 | no | blocked: D-37 |
| [T-301](tasks/T-301-metrics-stage-2a.md) | `METRICS.md`: volatility, lead-lag, large-move days, yield changes, new limits | Financial Analyst | | **yes** | todo |
| [T-302](tasks/T-302-contracts-stage-2a.md) | Freeze the Stage 2a contracts, update `SEQUENCE_FLOW.md` | Project Manager | T-301 and gate A | no | todo |
| [T-303](tasks/T-303-loader-and-database-stage-2a.md) | Four FRED series in the loader, view `mart.pipeline_run_history` | Data Engineer | proposal now; build after T-300, T-302 | **yes** | todo |
| [T-304](tasks/T-304-test-data-stage-2a.md) | Test data: new instruments, known answers, seeded loader runs, Stage 1 rows unchanged | Data Engineer | T-301, T-302, T-303 | no | todo |
| [T-305](tasks/T-305-analytics-service-stage-2a.md) | Analytics Service: nine instruments and the new functions | Financial Analyst | proposal after T-301; build after T-300, T-302 to T-304 | **yes** | todo |
| [T-306](tasks/T-306-test-strategy-and-cases-stage-2a.md) | Test strategy and test cases: changed TC-01, 02, 05, 09, 10, new TC-16 onward | QA Engineer | T-301, T-302; values after T-304 | no | todo |
| [T-307](tasks/T-307-existing-pages-nine-instruments.md) | Existing pages with nine instruments | Frontend Developer | T-300, T-302, T-304, T-305 | no | todo |
| [T-308](tasks/T-308-volatility-page.md) | Volatility page | Frontend Developer | proposal after T-301; build after T-307 | **yes** | todo |
| [T-309](tasks/T-309-pipeline-monitoring-page.md) | Data Pipeline Monitoring page (replaces T-204) | Frontend Developer | proposal after T-301; build after T-307 | **yes** | todo |
| [T-310](tasks/T-310-oil-impact-page.md) | Oil Impact page | Frontend Developer | proposal after T-301; build after T-307 | **yes** | todo |
| [T-311](tasks/T-311-automated-tests-stage-2a.md) | Automated tests: changed Stage 1 tests and the new cases | QA Engineer | T-306, T-303 to T-310 | no | todo |
| [T-312](tasks/T-312-full-run-stage-2a.md) | Full run, real-data check, defects | QA Engineer | T-311 | no | todo |
| [T-313](tasks/T-313-readme-and-stage-2a-review.md) | README with pages, sources, licences, structure and diagram; Stage 2a review | Project Manager | T-312 | no | todo |

### Order of work
1. **Now:** the user answers D-37. T-300 makes the baseline. T-301 can start at the same time, because it changes only `METRICS.md`.
2. **Proposals (documents only):** T-301 (Financial Analyst), then the T-305 proposal. The T-303 proposal (Data Engineer) can be written now. The T-308, T-309 and T-310 proposals (Frontend Developer) follow the T-301 draft.
3. **Approval gate A:** the user approves T-301, T-303, T-305, T-308, T-309 and T-310 in one sitting, and answers D-30 to D-36.
4. **T-302:** contracts frozen, and the `SEQUENCE_FLOW.md` change approved.
5. **Build:** T-303, then T-304 (Data Engineer). T-305 in parallel (Financial Analyst), finished after T-304. T-306 in parallel (QA Engineer).
6. **Pages, one after another:** T-307, T-308, T-309, T-310 (Frontend Developer).
7. **Tests:** T-311, then T-312. **Close:** T-313, then the user approves the end of Stage 2a.

### What can run in parallel
| Together | Why it is safe |
|---|---|
| T-300, T-301, T-303 proposal | T-300 restores code and runs tests. T-301 edits only `docs/METRICS.md`. A proposal edits only its task file. |
| T-303 or T-304 (Data Engineer), T-305 (Financial Analyst), T-306 (QA Engineer) | Different files: `ingestion/`, `db/` and `tests/unit/test_loader.py`; `analytics/`, `tests/unit/test_metrics.py` and `tests/unit/test_service.py`; `docs/testing/`. T-305 finishes only after T-304. |
| T-311 for a page that has passed QA, and the Frontend Developer on the next page | `tests/` and `app/` |

**Not in parallel:** T-303 and T-304 (same owner, both in `db/`); T-307 to T-310 (all change `app/main.py`, `app/theme.py` and `app/formatting.py`); T-301 and T-305 (T-305 builds on T-301).

### The Stage 1 suite during Stage 2a
Some Stage 1 tests fail on purpose between T-305 and T-311, because the contract changes what they check:

| From | Test that fails | Why | Fixed in |
|---|---|---|---|
| T-305 | `test_service.py` count of 15 | 45 items with nine instruments | T-305 (own unit test) |
| T-305 | TC-05 matrix | 9 by 9 instead of 5 by 5 | T-311 |
| T-307 | TC-01 step 3 | nine indicators instead of exactly five | T-311 |
| T-308 | TC-01 step 2, TC-10 sidebar | a new sidebar link | T-311 |

Each handoff lists the failing tests. Any failure not in this table is a defect. During this window, demonstrate the submission from the Stage 1 tag (T-300), not from `main`. Keep the window short: run T-307 to T-311 back to back.

### Stage 2a is done when
- [ ] The three pages and the nine instruments work on the test data and on real data (T-312).
- [ ] The full suite passes with 0 failed and 0 skipped, and TC-03 passes three times in a row (T-312).
- [ ] Every changed Stage 1 test has a recorded reason (T-311), and no Stage 1 value for the first five instruments changed.
- [ ] No real Dow Jones or Nikkei values are in Git (D-30).
- [ ] The README covers the new pages, sources and licences, and was followed by another person (T-313).

### Questions for the user
1. **D-37:** discard the uncommitted code draft (recommended)? Commit the Stage 1 documents and tag `stage-1-submission` (recommended)?
2. **D-31:** append the four symbols after the Stage 1 five (recommended), or group them?
3. **D-30:** may real `DGS10` and `DTWEXBGS` values go into Git (recommended: yes)? Does D-25 cover Dow Jones (recommended: yes) and Nikkei (recommended: no)?
4. **D-34:** age limits of 5, 5, 5 and 12 days?
5. **D-35:** show a `running` row older than a time limit as "Incomplete" (recommended)?
6. **D-36:** stay within 20 test cases (recommended), or go above?
7. At approval gate A: the yield "return" (D-32), the calendar rule (D-33), and the large-move definition (D-29), each proposed by the Financial Analyst in T-301.

## Stage 2b: later
**Not started.** It needs the user's go-ahead. Each major component needs a proposed implementation that the user approves before any code is written.

| ID | Task | Owner |
|---|---|---|
| T-201 | Kafka producer and consumer between the loader and PostgreSQL | Data Engineer |
| T-202 | dbt models and data tests | Data Engineer |
| T-203 | Airflow hourly DAG and run history | Data Engineer |
| T-204 | Replaced by T-309 (Stage 2a), which reads loader runs without Airflow. With Airflow, the page would also show DAG runs. | |
| T-205 | Decide on Dubai crude (D-02). Volatility was decided by the user (D-27). | user |

Notes from the Stage 1 reviews:
- T-202: add a dbt `unique` test on (`symbol`, `observation_date`) in `fact_market_prices` (D-21).
- T-203: a loader run that loses its database connection stays `running`. The run history must deal with that, for example by marking old `running` rows as failed.

The app reads only the `mart` schema in both stages. In Stage 1 that is a plain SQL view; in Stage 2 dbt builds it with the same columns, so the app and tests should need few changes.

## Main risks
| Risk | Response |
|---|---|
| The pipeline takes time away from the submission | Stage 2 stays closed until Stage 1 is done |
| Selenium is unstable on Streamlit reruns | Stable widget keys, explicit waits, fixed test data |
| An API or the internet fails during the demo | Tests and the demo can run on the fixed dataset |
| The specs promise more than Stage 1 delivers | Mark Kafka, dbt, Airflow and monitoring as Stage 2 in the BRD, TRD and SRS |
| Stage 2a is built on `main`, so a broken change reaches the submission | T-300 baseline and tag. Every task keeps the Stage 1 suite green, apart from the listed failures. Demonstrate from the tag while those failures exist. |
| Unreviewed code in the working tree (D-37) | Decided before any Stage 2a code. Changes only through a task. |
| New test data moves the Stage 1 values (`part_b()` draws five series in one random call) | T-304: Stage 1 rows unchanged byte for byte. New series from a separate draw. |
| A 9 by 9 heatmap is hard to read for people and for Selenium | T-307: all 81 values read with Selenium at 1366 px before T-311 |
| Licence of Dow Jones and Nikkei data | D-30: no real values in Git. The README cites the sources. |
| Waiting for approvals stalls the work | One approval gate (A) for all six proposals |
| Too many test cases for the BRD (10 to 20) | D-36 |

## Future
Ideas that are outside the current scope. Each needs the user's go-ahead.
- Quick date-range presets (1M, 6M, 1Y, 5Y, all) on Price Comparison and Correlation Analysis, from the working-tree draft (D-37). This needs a contract change, because the Price Comparison dates must start empty for TC-08.
- More instruments: Russell 2000, gold, EUR/USD (from the same draft). SRS section 11 lists "more international stock market indices".
