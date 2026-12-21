# Requirements review

Reviewed BRD v1.1, TRD v1.1 and SRS v1.0 on 2026-12-21. No requirement has been changed. A decision is **proposed** unless it is marked as approved or as a **working default**. A working default is used in Stage 1, but the user has not approved it individually.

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
- **Confirmed on 2026-12-21** with live requests: both EIA series return daily prices from 2017-01-03 to 2026-12-15 with no duplicates. EIA sends the price as text, so the loader must convert it.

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
**Status: working default for Stage 1, accepted on 2026-12-21 together with D-05, D-06, D-09, D-13, D-14 and D-16 to D-18, not approved individually**
- **Gap:** WTI spot was -$36.98 on 2020-04-20, confirmed in the live EIA data. A percentage return into or out of that day is meaningless and would distort the correlations.
- **Proposed:** Store and show the real price. Set the return to null when either price is zero or negative, and show how many were excluded. The dbt range test must allow negative WTI.

### D-05: How much history is loaded?
**Status: working default for Stage 1, see D-04**
- **Gap:** The specs do not say. FRED provides only 10 years of daily S&P 500 history.
- **Proposed:** Load from 2017-01-01 for every instrument, so all of them cover the same period.
- **Licensing:** S&P prohibits reproducing this series without permission. Run the app locally, and do not commit data files or host it publicly.

### D-06: When is data "outdated" (FR-037)?
**Status: working default for Stage 1, see D-04**
- **Gap:** No thresholds are given. The EIA page for daily Brent showed a release on 2026-12-16 and the next on 2026-12-23, so a value several days old is normal.
- **Proposed:** Mark as outdated when the latest observation is older than 5 days for the S&P 500, NASDAQ and VIX, 12 days for Brent and WTI, and 90 days for Dubai.

### D-07: How is volatility defined?
**Status: not in Stage 1. Decide in Stage 2.**
- **Gap:** The TRD requires the model `int_market_volatility` and the project brief lists volatility, but the SRS has no requirement or formula for it.
- **Proposed:** Standard deviation of daily returns over 30 observations, multiplied by the square root of 252. Show it on Market Overview.

## Technical decisions
D-09, D-13, D-14, D-16, D-17 and D-18 are working defaults for Stage 1. The others are proposed and apply only in Stage 2.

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

## Decisions from the Stage 1 reviews
D-19 to D-22 were made during the review of T-005, T-006 and T-010 on 2026-12-21. No requirement is changed. Each one records how an existing requirement or contract is read. **Status of D-19 to D-22: decided by the Project Manager. The user may overrule any of them.** D-23 was decided by the user.

### D-19: Is `meta.schema_migrations` part of the contract?
- **Gap:** `python -m db.setup` keeps a table of the applied migrations. `CONTRACTS.md` did not list it.
- **Options:** (a) list it as an internal table that no application role can read; (b) move it to its own schema; (c) remove it and make every migration safe to repeat.
- **Decision:** (a). The table helps meet NFR-011, because schema changes are kept as numbered files and the table records which have been applied. QA showed that `oil_loader` and `oil_app` cannot read it (NFR-009). A separate schema would add a fifth schema that D-14 does not have. Repeatable migrations would be harder to get right than one small table.
- **Recorded in:** `CONTRACTS.md` section 2.

### D-20: How does the contract describe nullability of the view?
- **Gap:** `CONTRACTS.md` marks six view columns as not null. PostgreSQL reports every column of a view as nullable, so a check of `information_schema.columns` on `mart.fact_market_prices` will always disagree.
- **Options:** (a) keep "no" and say it describes the data, which is guaranteed by the `NOT NULL` columns of `raw.market_prices`; (b) mark every view column as nullable; (c) make the view a table, or add checks to it.
- **Decision:** (a). The app can rely on those columns never being null, and this is what the contract has to tell the Financial Analyst. (b) would be accurate for the catalog but would push the app to handle nulls that cannot occur. (c) adds structure that Stage 2's dbt model would replace anyway.
- **Recorded in:** `CONTRACTS.md` section 2.

### D-21: Is "one row per symbol and date" safe when the unique key includes `source`?
- **Gap:** TRD 6 requires the unique key on `symbol`, `observation_date` and `source`. The view promises one row per symbol and date. The database alone does not enforce that.
- **Options:** (a) accept it for Stage 1, because D-01 (approved) gives each symbol exactly one provider; (b) add a second unique key on `symbol` and `observation_date`; (c) remove `source` from the key.
- **Decision:** (a). (c) would contradict TRD 6. (b) would make the TRD's key redundant and make D-01 impossible to change without a migration. Under (a) three things protect the rule: `SERIES` in `ingestion/models.py` is the only place a provider is assigned, `analytics/metrics.py` raises `ValueError` on a repeated date, and the loader handoff and QA both counted 12568 rows and 12568 distinct (symbol, date) pairs. Giving a symbol a second provider is a contract change.
- **Stage 2:** the dbt model `fact_market_prices` gets a `unique` test on (`symbol`, `observation_date`) (T-202).
- **Recorded in:** `CONTRACTS.md` section 2.

### D-22: Does database recovery need a test case?
- **Gap:** An early draft of TC-10 had a step 5 that needed a working database. It was removed in T-009. QA instead stopped and restarted the project database once, by hand, and the app showed data again without a restart (`TEST_EXECUTION_REPORT.md`, section 7).
- **Options:** (a) no new test case, and the manual check stays in the report as supporting evidence; (b) a new manual case TC-16; (c) restore step 5 in the automated TC-10.
- **Decision:** (a). No requirement asks for recovery: TC-10 tests NFR-014, understandable error messages, and covers it completely. The 15 cases come from `SEQUENCE_FLOW.md`, which the user approved, so a 16th case would change the approved set. (c) would have to stop the database during the automated run, which TC-10's precondition and `CONTRACTS.md` section 7 forbid. Recovery follows from "No caching in Stage 1" (`CONTRACTS.md` section 5), and the manual check shows that it works.
- **If the user wants it:** (b), written by the QA Engineer as a manual case that is not automated.

### D-23: Where do real index values and screenshots of them belong?
**Status: decided by the user on 2026-12-21**
- **Gap:** Commit `b242228` contains three screenshots, `docs/testing/screenshots/real-data-*.png`, that show real S&P 500, NASDAQ and VIX values from FRED, and `TEST_EXECUTION_REPORT.md` section 5 quoted real index values. D-05 ("Licensing") says the S&P 500 series may not be reproduced without permission, and T-011 requires that `git ls-files` lists no real market data.
- **Options:** (a) keep them and keep the repository private; (b) remove them from Git in a new commit and keep them outside Git; (c) crop or blur the S&P 500 and NASDAQ values.
- **Decision:** (b). Real index values, and screenshots that show them, are kept outside Git. The three screenshots stay on the local disk for the defence and are listed in `.gitignore`. The real index values are removed from `TEST_EXECUTION_REPORT.md`. Test data in `db/test_data/` is made up and is not affected.
- **Accepted trade-off:** the files and values remain in the history of commit `b242228`. Rewriting the history was not chosen.
- **Effect:** evidence that the app works on real data is the text of the execution report (section 5) and the T-006 and T-010 reviews. The screenshots can be shown from the local copy during the defence.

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
