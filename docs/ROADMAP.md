# Roadmap

Last updated 2026-12-21.

## Goal
The course requires a **Selenium project before finals**: a test strategy, test cases, and an automation script that tests the project's sequence flow. Using our own project is allowed, and it needs a UI.

On 2026-12-21 the user split the work into two stages. **Stage 1 is what gets submitted. Do not start Stage 2 until Stage 1 is done and the user says so.**

## Where the project stands
**Exists:** BRD, TRD, SRS, and FRED and EIA keys (untested). **There is no application code or test yet.**

## Stage 1: the submission
FRED and EIA → Python loader → PostgreSQL → Streamlit (three pages) ← Selenium and PyTest

| ID | Task | Owner | Depends on | Status |
|---|---|---|---|---|
| T-001 | Project repository, keys in `.env`, `.env.example`, pinned dependencies | Data Engineer | | todo |
| T-002 | Short design: tables, shared functions, widget keys in `CONTRACTS.md`. **The user approves it before any code is written.** | Project Manager | | todo |
| T-003 | `METRICS.md`: returns, correlation, rolling correlation, with worked examples | Financial Analyst | | todo |
| T-004 | Test Strategy and 10 to 20 Test Cases | QA Engineer | T-002, T-003 | todo |
| T-005 | PostgreSQL in Docker Compose, schema, and a fixed test dataset | Data Engineer | T-001, T-002 | todo |
| T-006 | Loader for FRED and EIA, safe to run twice | Data Engineer | T-005 | todo |
| T-007 | `analytics/`: returns, correlation, rolling correlation, with unit tests | Financial Analyst | T-001, T-003 | todo |
| T-008 | Streamlit: Market Overview, Price Comparison, Correlation Analysis | Frontend Developer | T-005, T-007 | todo |
| T-009 | Selenium and PyTest scripts for the sequence flow and the test cases | QA Engineer | T-004, T-008 | todo |
| T-010 | Full run, HTML report, defects fixed and retested | QA Engineer | T-006, T-009 | todo |
| T-011 | README with setup and demo steps, final review | Project Manager | T-010 | todo |

### Sequence flow that Selenium must cover
1. Open the app and see Market Overview.
2. Check that all five indicators show a value and an observation date.
3. Open Price Comparison and select Brent and S&P 500.
4. Set the date range and generate the chart.
5. Open Correlation Analysis, choose the pair and period, and check the result and the number of paired observations.

Tests run on the fixed dataset, never on live APIs, so a demo does not depend on the internet.

### Stage 1 is done when
- [ ] The Test Strategy and 10 to 20 Test Cases are written, and each case links to a requirement
- [ ] One command runs the Selenium suite and produces a report with pass and fail results
- [ ] The sequence flow passes three times in a row
- [ ] The app works with real FRED and EIA data
- [ ] Another person can start the app and run the tests from the README

## Stage 2: if time allows
| ID | Task | Owner |
|---|---|---|
| T-201 | Kafka producer and consumer between the loader and PostgreSQL | Data Engineer |
| T-202 | dbt models and data tests | Data Engineer |
| T-203 | Airflow hourly DAG and run history | Data Engineer |
| T-204 | Data Pipeline Monitoring page and its Selenium tests | Frontend Developer, QA Engineer |
| T-205 | Decide on Dubai crude (D-02) and volatility (D-07) | user |

The app reads only the `mart` schema in both stages. In Stage 1 that is a plain SQL view; in Stage 2 dbt builds it with the same columns, so the app and tests should need few changes.

## Main risks
| Risk | Response |
|---|---|
| The pipeline takes time away from the submission | Stage 2 stays closed until Stage 1 is done |
| Selenium is unstable on Streamlit reruns | Stable widget keys, explicit waits, fixed test data |
| An API or the internet fails during the demo | Tests and the demo can run on the fixed dataset |
| The specs promise more than Stage 1 delivers | Mark Kafka, dbt, Airflow and monitoring as Stage 2 in the BRD, TRD and SRS |
