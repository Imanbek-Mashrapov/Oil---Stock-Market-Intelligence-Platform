# Requirements review

Reviewed BRD v1.1, TRD v1.1 and SRS v1.0 on 2026-12-21. No requirement has been changed. A decision is **proposed** unless it is marked as approved.

## Decisions that affect results or scope

### D-00: What is delivered first?
**Status: approved by the user on 2026-12-21**
- **Conflict:** The specs describe a full data pipeline. The course asks for a UI, a test strategy, test cases and Selenium automation of the sequence flow.
- **Decision:** Kafka, dbt, Airflow and the pipeline monitoring page move to Stage 2. Stage 1 is a simple loader, PostgreSQL, three Streamlit pages and the test deliverables. See `docs/ROADMAP.md`.
- **Effect on other decisions:** D-08, D-10 to D-12 and D-15 apply only in Stage 2. For D-09, Python calculates all metrics in Stage 1.

### D-01: What is EIA used for?
**Status: approved by the user on 2026-12-21**
- **Conflict:** At least two providers are required (BRD 9, TRD 15) and the DAG has an EIA step (TRD 8.2), but the source table (TRD 4.1) takes all six series from FRED and names no EIA series.
- **Decision:** Brent (`RBRTE`) and WTI (`RWTC`) come from EIA only, using API v2, route `petroleum/pri/spt`, daily. The S&P 500, NASDAQ and VIX come from FRED. Do not collect `DCOILBRENTEU` or `DCOILWTICO`.
- **Why:** FRED's Brent and WTI are EIA data, so loading both adds duplicates without an independent check.
- **Accepted trade-off:** There is no fallback for Brent and WTI. If EIA is down, the last stored prices stay visible and are marked outdated when they pass the limit.
- **Dubai crude:** The FRED series is the only one named in the specs. Whether to keep it is D-02.
- **To confirm:** The EIA route and series IDs come from a third-party tutorial. Check them against EIA's route metadata at the start of T-006.

### D-02: How is Dubai crude handled?
**Status: not in Stage 1. Decide in Stage 2.**
- **Conflict:** Dubai is in scope "where available" (BRD 7.1) and has a series ID (TRD 4.1), but it has no staging model and is not on the Market Overview page. FR-032 asks for a matrix of "supported instruments".
- **Problem:** The FRED series is a monthly average. Joining it to daily data on common dates would leave about one point a month.
- **Proposed:** Collect it, add `stg_dubai_prices`, and show it on Price Comparison labelled "monthly average". Leave it out of daily returns, volatility and correlation.

### D-03: What exactly is correlated?
**Status: approved by the user on 2026-12-21**
- **Gap:** The specs say Pearson correlation after aligning dates, but not whether it uses prices or returns. Price levels that both trend can look strongly related when they are not.
- **Decision:** Correlate daily percentage returns only. There is no price-level option. Align each pair on common dates first, then calculate returns. Require 30 paired observations. Offer rolling windows of 30, 60 and 90 observations, with 30 as the default.

### D-04: How are zero and negative prices handled?
- **Gap:** WTI spot was -$36.98 on 2020-04-20. A percentage return into or out of that day is meaningless and would distort the correlations.
- **Proposed:** Store and show the real price. Set the return to null when either price is zero or negative, and show how many were excluded. The dbt range test must allow negative WTI.

### D-05: How much history is loaded?
- **Gap:** The specs do not say. FRED provides only 10 years of daily S&P 500 history.
- **Proposed:** Load from 2017-01-01 for every instrument, so all of them cover the same period.
- **Licensing:** S&P prohibits reproducing this series without permission. Run the app locally, and do not commit data files or host it publicly.

### D-06: When is data "outdated" (FR-037)?
- **Gap:** No thresholds are given. The EIA page for daily Brent showed a release on 2026-12-16 and the next on 2026-12-23, so a value several days old is normal.
- **Proposed:** Mark as outdated when the latest observation is older than 5 days for the S&P 500, NASDAQ and VIX, 12 days for Brent and WTI, and 90 days for Dubai.

### D-07: How is volatility defined?
**Status: not in Stage 1. Decide in Stage 2.**
- **Gap:** The TRD requires the model `int_market_volatility` and the project brief lists volatility, but the SRS has no requirement or formula for it.
- **Proposed:** Standard deviation of daily returns over 30 observations, multiplied by the square root of 252. Show it on Market Overview.

## Technical decisions

| ID | Conflict or gap | Proposed |
|---|---|---|
| D-08 | TRD 6.3 names `fact_*` tables and TRD 7.5 names different `mart_*` models | Build both as dbt models. `fact_market_prices` and `fact_market_correlations` hold the data; the three `mart_*` models are page-ready views on top. |
| D-09 | Returns and correlations could be calculated in dbt or in Python | dbt calculates daily returns, volatility and the default correlations. Python (`analytics/`) calculates correlations for the dates and window a user picks. QA tests that both give the same answer. |
| D-10 | The consumer is a running service (TRD 13), but the DAG must verify loading (TRD 8.2) | The consumer commits its offset only after the database commit. The DAG waits until committed offsets reach the last published offsets. The message format stays as in the TRD. |
| D-11 | The DAG runs dbt, then tests, then updates marts (TRD 8.2), but a plain dbt run builds marts before the tests | Build and test staging and intermediate first, then build marts only if those pass. A failure leaves the old marts in place (NFR-006). |
| D-12 | Invalid messages are only "logged" (FR-011), so they cannot be reviewed or replayed | Also store them in `meta.rejected_messages` with the reason. |
| D-13 | Providers revise past values; the specs cover duplicates only | Refetch a 30-day lookback each run. Update the row only when the price changed. |
| D-14 | TRD 6.2 lists three schemas, but TRD 6.3 uses a fourth, `meta` | Use four: `raw`, `staging`, `mart`, `meta`. |
| D-15 | Kafka needs a "coordination service" (TRD 13) | Use Kafka's built-in KRaft mode. No ZooKeeper container. |
| D-16 | The message requires a currency and unit, but VIX is an index | Allow a null currency. Use the unit `index_points` for indices. |
| D-17 | FR-040 asks for API tests, but the platform has no API | Test the FRED and EIA clients against recorded responses, and the Streamlit health endpoint with Requests. |
| D-18 | The test layers differ between the TRD and the project brief | Use the brief's five layers. Functional tests count as UI tests, and regression means rerunning the full suite. |

## Document errors to correct
**BRD, TRD and SRS:** mark Kafka, dbt, Airflow and pipeline monitoring as Stage 2 (D-00).

**SRS FR-031 to FR-033 and TRD 10.2:** say that correlation uses daily percentage returns, with at least 30 paired observations (D-03).

**TRD 4.1:** change the Brent and WTI rows to provider EIA, series `RBRTE` and `RWTC` (D-01). The TRD 5.1 example message also needs `"source": "EIA"` for Brent.

The SRS section 8 traceability table does not match the BRD:

| BRD ID | BRD meaning | SRS table says | Should be |
|---|---|---|---|
| BR-009 | Date filtering | FR-017, dbt | FR-029 |
| BR-010 | Latest observation and timestamp | FR-038 to FR-042, testing | FR-025, FR-026 |
| BR-011 | Data quality validation | Missing | FR-005, FR-009, FR-017 |
| BR-012 | Automated testing | Missing | FR-038 to FR-042 |

## Sources
- [FRED POILDUBUSDM](https://fred.stlouisfed.org/series/POILDUBUSDM): monthly Dubai average
- [FRED SP500](https://fred.stlouisfed.org/series/SP500): 10-year limit and licensing
- [EIA daily Brent](https://www.eia.gov/dnav/pet/hist/RBRTED.htm): release dates
- [Negative WTI price](https://datahub.io/datapressr/wti-went-negative): -$36.98 spot, a secondary source
- [EIA API v2 tutorial](https://www.oilpriceapi.com/blog/eia-api-python): route and series IDs, a third-party source
