# Roadmap

Last updated 2026-12-21.

## Goal
The course requires a **Selenium project before finals**: a test strategy, test cases, and an automation script that tests the project's sequence flow. Using our own project is allowed, and it needs a UI.

On 2026-12-21 the user split the work into two stages. **Stage 1 is what gets submitted. Do not start Stage 2 until Stage 1 is done and the user says so.**

## Where the project stands
**On 2026-12-21:** the database, the loader, the Analytics Service, the three pages and all tests exist, and the submission has passed its final run. The work is committed and pushed (`b242228` on `main`). PostgreSQL runs in Docker. `oil_stock` holds 12568 real prices from FRED and EIA (2017-01-03 to 2026-12-18). The final full run on the code after every fix: 174 passed, 0 failed, 0 skipped, no warnings ([execution report, section 11](testing/TEST_EXECUTION_REPORT.md)). TC-03 passed three times in a row. T-001 to T-010 are done.

**Before Stage 1 can close:** only T-011. `README.md` is written (not yet committed). Next, the QA Engineer follows it from a fresh clone, using only the README; the setup notes for that check are in the T-011 handoff. The question about the three screenshots with real S&P 500 values is decided (D-23): they are removed from Git in the next commit and kept locally; they remain in the history of `b242228`.

**Open defects:** none. [DEF-001](testing/defects/DEF-001.md) (low, a pandas deprecation warning) was fixed, retested and closed on 2026-12-21.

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
| T-011 | README with setup and demo steps, final review | Project Manager | T-010 | in-qa: README written; fresh-clone check by the QA Engineer next |

Each task has a file in `docs/tasks/` with its acceptance criteria. T-002 got one on 2026-12-21 so that its QA check had a place to be recorded.

### Sequence flow
The diagram, the test cases and the link between them are in `docs/SEQUENCE_FLOW.md`. TC-03 is the main flow.

Tests run on the fixed dataset, never on live APIs, so a demo does not depend on the internet.

### Stage 1 is done when
- [x] The Test Strategy and 15 Test Cases are written, and each case links to a requirement. Evidence: [TEST_STRATEGY.md](testing/TEST_STRATEGY.md), [TEST_CASES.md](testing/TEST_CASES.md), T-004 review.
- [x] One command runs the Selenium suite and produces a report with pass and fail results. Evidence: `python -m pytest` writes `tests/reports/report.html`; [execution report, section 11](testing/TEST_EXECUTION_REPORT.md), T-009 and T-010 reviews.
- [x] The sequence flow passes three times in a row. Evidence: [execution report, sections 4 and 11](testing/TEST_EXECUTION_REPORT.md).
- [x] The app works with real FRED and EIA data. Evidence: [execution report, section 5](testing/TEST_EXECUTION_REPORT.md), T-006 and T-010 reviews. The three `real-data-*.png` screenshots show real index values, so they are kept locally for the defence, not in the repository (D-23).
- [ ] Another person can start the app and run the tests from the README. Open: T-011.

Ticked on 2026-12-21 in the T-010 review; T-001 and T-002 were done the same day. T-011 checks each link again before Stage 1 closes.

### Follow-ups after Stage 1
Found in the Stage 1 reviews. None blocks the submission, and none should be done before it: a change to code or tests after the final run means repeating the final run.

| From | Follow-up | Owner |
|---|---|---|
| T-009 | `tests/conftest.py` lines 117 to 119 wait for a port to close in a loop with no pause, for up to 15 s. Add a short pause to the condition loop, and say in the test strategy that this is allowed. | QA Engineer |
| T-007 | A query that hangs after connecting has no time limit. Consider a statement timeout. | Financial Analyst |
| T-008 | `app/formatting.py` has no unit tests; the formats are checked only in the browser. | Frontend Developer |

## Stage 2: if time allows
| ID | Task | Owner |
|---|---|---|
| T-201 | Kafka producer and consumer between the loader and PostgreSQL | Data Engineer |
| T-202 | dbt models and data tests | Data Engineer |
| T-203 | Airflow hourly DAG and run history | Data Engineer |
| T-204 | Data Pipeline Monitoring page and its Selenium tests | Frontend Developer, QA Engineer |
| T-205 | Decide on Dubai crude (D-02) and volatility (D-07) | user |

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
