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
**Status: not in Stage 1. On 2026-12-21 the user decided to build a Volatility page in Stage 2a (D-27). The formula is set in T-301, starting from the proposal below.**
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
D-19 to D-22 were made during the review of T-005, T-006 and T-010 on 2026-12-21. No requirement is changed. Each one records how an existing requirement or contract is read. **Status of D-19 to D-22: decided by the Project Manager. The user may overrule any of them.** D-23 was decided by the user. D-24 was decided by the Project Manager during T-011; the user may overrule it. D-25 was decided by the user.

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

### D-24: May real EIA oil prices be kept in Git?
**Status: decided by the Project Manager on 2026-12-21, in the T-011 fix of DEF-003. The user may overrule it.**
- **Gap:** T-011 criterion 5 said that `git ls-files` lists no "real market data", and D-05 ("Licensing") says not to commit data files. D-23 covers only real index values. The repository still holds a few real EIA oil prices, in tests and in project documents: for example the negative WTI price of 2020-04-20 (-36.98) in unit tests, a recorded EIA response and the worked examples of `METRICS.md`, and a few recent Brent and WTI prices in the test execution report and the task records. The QA retest of DEF-003 lists the places found on 2026-12-21. The README said that no market data is committed (DEF-003).
- **Options:** (a) allow a few real EIA prices in Git, because EIA publishes US government data that is in the public domain, unlike the S&P 500, NASDAQ and VIX series from FRED; say so in the README and narrow criterion 5 to real index values; (b) replace them with made-up values, which changes a unit test and its fixture (Data Engineer) and the execution report (QA Engineer), and then the final full run must be repeated; (c) rewrite the Git history.
- **Decision:** (a). The licence reason behind D-05 and D-23 is the S&P restriction, which does not apply to EIA data. The four WTI prices are a deliberate test of a real negative price (D-04). Option (b) would change tests after the final run for no licence gain, and (c) was already rejected in D-23.
- **Rule from now on:** real S&P 500, NASDAQ and VIX values, and screenshots that show them, stay outside Git (D-23). A few real EIA prices are allowed in tests and project documents. Loaded datasets (database dumps, exports of `oil_stock`) are still not committed, whatever the source.
- **Not verified here:** the public-domain status rests on EIA's copyright and reuse notice (see Sources); that page was not opened during this review.
- **Recorded in:** `README.md` ("Data licence"), T-011 criterion 5.

### D-25: May figures calculated from real index data be kept in Git?
**Status: decided by the user on 2026-12-21: option (a), allow them.** Index levels and changes in points stay out of Git (D-23).
- **Gap:** D-23 keeps real index **levels** (and changes in points) out of Git. The QA retest of DEF-003 found that `TEST_EXECUTION_REPORT.md` section 5 and the T-011 QA notes still contain figures **calculated** from real S&P 500, NASDAQ and VIX data: percentage changes, one rebased value of a real-data comparison (start = 100), and real-data correlation coefficients. No decision covers these.
- **Options:** (a) allow them: they are a few results of the app, not the series, and they are the evidence that the app works on real data; (b) remove them as well, which changes the execution report (QA Engineer) and the task records, but no code or test, so the final run stands; (c) rewrite the Git history (already rejected in D-23).
- **Recommendation:** (a). A handful of percentages and coefficients cannot be used to rebuild the series, and removing them would weaken the only committed evidence for "the app works with real data". If the user prefers the strict reading of D-05, (b).
- **Decision:** (a). The percentage changes, the rebased value and the correlation coefficients stay in the execution report and the task records. Nothing is changed.

## Decisions for Stage 2a
Recorded on 2026-12-21 while planning Stage 2a. No requirement is changed. D-26 to D-30 record what the user decided. D-31 to D-37 are open or proposed: each says who proposes the answer and who approves it. The questions are repeated in `ROADMAP.md`, section "Stage 2a".

### D-26: What is Stage 2a, and where is it built?
**Status: decided by the user on 2026-12-21**
- **Decision:** Stage 1 is complete. Stage 2a adds three pages (Volatility, Data Pipeline Monitoring, Oil Impact) and four instruments from FRED (Dow Jones `DJIA`, Nikkei 225 `NIKKEI225`, US 10-year Treasury yield `DGS10`, US dollar index `DTWEXBGS`), with their tests. It is built directly on `main`. The user chose this over a separate branch.
- **Still not built:** Kafka, dbt, Airflow and Dubai crude (D-02). They need the user's go-ahead.
- **Rule from D-00 that stays:** the course submission (test strategy, test cases, Selenium automation of the sequence flow) must keep working after every Stage 2a change. Every Stage 1 test must still pass. A Stage 1 test or expected value may change only with a recorded reason (T-311).
- **Effect:** because there is no branch, the last reviewed Stage 1 state must be easy to find again. See D-37 and T-300.

### D-27: Is volatility built?
**Status: decided by the user on 2026-12-21: yes, on its own page.**
- **Requirement basis:** TRD 7.5 names `int_market_volatility`, and the project brief lists volatility. The SRS has no requirement or formula (D-07).
- **Decision:** a Volatility page shows the rolling volatility of daily returns for each instrument, with windows of 30, 60 and 90 observations.
- **Open, for the Financial Analyst's proposal in T-301 (user approves):** whether the figure is annualised (D-07 proposed multiplying by the square root of 252), how DGS10 is handled (D-32), and how excluded returns (D-04) count inside a window.
- **Effect on D-07:** D-07 proposed showing volatility on Market Overview. The user chose a separate page, so Market Overview does not change for volatility.

### D-28: What does Data Pipeline Monitoring show without Airflow?
**Status: decided by the user on 2026-12-21**
- **Conflict:** FR-035 and FR-036 ask for the latest pipeline status and the last successful update. UC-004 has the precondition "Airflow is configured". FR-022 sits in the Airflow section. Airflow is not built (D-26).
- **Decision:** the page reads the loader runs in `meta.pipeline_runs` (one row per run of `python -m ingestion.load`) and the data freshness of each instrument. In Stage 2a, one loader run is one "pipeline execution". The UC-004 precondition is read as "pipeline execution metadata is available", which the loader provides. No Kafka and no Airflow.
- **Contract effect:** `oil_app` cannot read `meta` (`CONTRACTS.md` section 2). The proposal is a read-only view in `mart` (`CONTRACTS.md` section 8). The app keeps reading only `mart`.
- **Open:** how a run that never finished is shown (D-35).

### D-29: Oil Impact page
**Status: decided by the user on 2026-12-21. Scope addition: not in the BRD, TRD or SRS.**
- **Decision:** an Oil Impact page shows (1) the lead-lag correlation of Brent and WTI daily returns with each market instrument's returns 0 to 5 trading days later, and (2) how the instruments moved on days of large oil moves.
- **Relation to the specs:** BRD 7.1 C lists Pearson and rolling correlation but no lagged correlation. SRS section 11 lists "Historical event studies" as a future enhancement. The user added the page on purpose. BRD 7.2 is not affected: the page makes no forecast and no investment recommendation.
- **Wording rule:** the page states that correlation is not causation (SRS section 10, `METRICS.md` "How to read these numbers"). It must not call a lag a "cause", an "effect" or a "prediction". The page name "Oil Impact" is the user's choice, so the notice is shown on the page itself (`impact_notice`, `CONTRACTS.md` section 8).
- **Open, for the Financial Analyst's proposal in T-301 (user approves):** what one lag step is (the next shared date of the pair, or the next observation of the market instrument), the minimum pairs at each lag, which instruments count as "market instruments" (whether DGS10 and the dollar index are included, D-32), what a "large oil move" is (a fixed percentage, a percentile or a number of standard deviations), and which returns are shown for those days (same day only, or also the next days).

### D-30: Four new FRED instruments and their licences
**Status: instruments and the Git rule for Dow Jones and Nikkei decided by the user on 2026-12-21. The rest is open (see below).**
- **Decision:** add `DJIA`, `NIKKEI225`, `DGS10` and `DTWEXBGS` from FRED. Each has exactly one provider (D-01, D-21). Real Dow Jones and Nikkei values, and screenshots that show them, never go into Git, as for the S&P 500 (D-05, D-23).
- **Terms, read on 2026-12-21 from the FRED series pages (series notes and the "Copyrighted" or "Public Domain" label):**

| Series | FRED label | Terms in the series notes | Units, frequency | History on FRED |
|---|---|---|---|---|
| `DJIA` | Copyrighted: Pre-Approval Required | S&P Dow Jones Indices LLC. Reproduction in any form is prohibited without prior written permission. | Index, daily close | 2016-12-19 to 2026-12-18: only the last 10 years, like `SP500` |
| `NIKKEI225` | Copyrighted: Citation Required | Nikkei Inc. Downloading the data for research reports or research projects is permitted. Redistributing the data itself, or research reports with Nikkei data, to third parties requires reporting back to Nikkei Inc. for permission. | Index, daily close | from 1949-05-16 |
| `DGS10` | Public Domain: Citation Requested | Board of Governors of the Federal Reserve System, H.15 release | **Percent** (a yield, not a price), daily | not read from the page; long history |
| `DTWEXBGS` | Public Domain: Citation Requested | Board of Governors of the Federal Reserve System, H.10 release | Index, January 2006 = 100, daily | from 2006-01-02 |

- **Not confirmed:** the FRED legal page that each label links to (`fred.stlouisfed.org/legal`) was not opened. This review is not legal advice.
- **Observed publication lag on 2026-12-21:** `DJIA` and `NIKKEI225` had values to 2026-12-18 (a Friday). `DGS10` had values to 2026-12-17. `DTWEXBGS` had values only to 2026-12-11, updated on 2026-12-14, with the next release on 2026-12-21. The dollar index is published weekly, so a value 10 days old is normal (D-34).
- **Effect of the 10-year window of `DJIA`:** loading from 2017-01-01 (D-05) works now. From early 2027, a new empty database can no longer get the first days of 2017 from FRED. Rows already stored stay.
- **Open questions for the user:**
  1. May real `DGS10` and `DTWEXBGS` values go into Git, as EIA prices may (D-24)? **Recommendation:** yes, because both are public domain. Cite the source in the README.
  2. Does D-25 (figures calculated from real index data may go into Git) cover Dow Jones and Nikkei? **Recommendation:** yes for Dow Jones, which has the same terms as the S&P 500. For Nikkei, keep calculated figures out of Git as well. The terms name "research reports (information with Nikkei data)" given to third parties, and a submitted course report may count as one. The user should check this with the course rules.
  3. The README must cite Nikkei Inc. and the Federal Reserve Board as sources (citation required or requested). This is part of T-313.

### D-31: Symbols and standard order for nine instruments
**Status: proposed by the Project Manager. The user approves.**
- **Gap:** `CONTRACTS.md` section 1 fixes a standard order for lists, table columns and pair names. It does not say where new instruments go. Symbols end up in database rows, widget keys and test names, so they are hard to change later (ADR-001).
- **Symbols:** use the FRED series IDs `DJIA`, `NIKKEI225`, `DGS10` and `DTWEXBGS`. None contains `_`, which separates the two symbols in a pair key such as `cmp_pair_BRENT_SP500_coefficient`. Display names: "Dow Jones", "Nikkei 225", "US 10-year Treasury yield", "US dollar index (broad)".
- **Options for the order:**
  - (a) **Append:** `BRENT, WTI, SP500, NASDAQ, VIX, DJIA, NIKKEI225, DGS10, DTWEXBGS`. The Stage 1 five keep their positions. Today's 5 by 5 matrix becomes the top-left block of the 9 by 9 matrix, so the expected values of TC-05 grow without moving. Every Stage 1 pair key stays valid.
  - (b) **Grouped:** `BRENT, WTI, SP500, NASDAQ, DJIA, NIKKEI225, VIX, DGS10, DTWEXBGS`. Easier to read, because the equity indices sit together. Every Stage 1 pair key also stays valid, because the five keep their relative order. But VIX moves, so the matrix rows and columns of TC-05 move as well.
- **Recommendation:** (a). It protects the submission's expected values best, and Market Overview can still show the instruments in groups (`CONTRACTS.md` section 8).

### D-32: What is a "return" for the 10-year Treasury yield?
**Status: open. The Financial Analyst proposes in T-301 and the user approves. The Project Manager does not choose the formula.**
- **Gap:** `DGS10` is a yield in percent (for example 4.99), not a price. `METRICS.md` section 2 defines returns as a percentage change of a price. Every return-based figure (correlation, matrix, volatility, lead-lag, large-move days) depends on this.
- **Options for the proposal to weigh:** (a) treat the yield like a price and use its percentage change; (b) use the change in percentage points (or basis points) as the daily change for yields; (c) leave `DGS10` out of return-based figures and show it only on Market Overview and Price Comparison.
- **Questions the proposal must also answer:** how `DGS10` is shown on Market Overview (for example `4.99%`, with the change in percentage points); whether a yield is rebased on Price Comparison; how a zero or negative yield is handled (D-04 is written for prices); and whether a matrix that mixes percentage changes and point changes stays comparable.

### D-33: Different trading calendars and time zones
**Status: open. The Financial Analyst proposes in T-301 and the user approves.**
- **Gap:** D-03 aligns each pair on common dates. Nikkei closes at 15:00 Tokyo time, which is before Brent and the US markets close on the same date, so a Nikkei return for a date happened mostly before the other returns for that date. Japanese holidays add unmatched dates. `DGS10` has no value on US bond-market holidays when stock markets are open. `DTWEXBGS` follows Federal Reserve holidays.
- **Options:** (a) keep same-date alignment (D-03) for every pair and explain the timing in "How to read these numbers"; (b) shift Nikkei by one trading day for some figures. For Oil Impact, lag 1 and later already compare oil with the following days.
- **Recommendation for the proposal:** (a), because it keeps one rule for every page and every test. The proposal may argue otherwise.

### D-34: When are the new instruments "outdated"?
**Status: proposed working default. The Financial Analyst confirms it in T-301 and the user approves.** It extends D-06.
- **Proposed limits:** `DJIA` 5 days, `NIKKEI225` 5 days, `DGS10` 5 days, `DTWEXBGS` 12 days.
- **Why:** the US indices already use 5 days. Nikkei's longest regular closures (New Year, Golden Week) leave at most about 5 days between values. `DGS10` is published one business day later. `DTWEXBGS` is published weekly, on Mondays, for the week before. On 2026-12-21 its latest value was 10 days old, just before a release (D-30).
- **Accepted trade-off:** a rare extra Japanese holiday can mark Nikkei outdated for a day.

### D-35: How is a loader run that never finished shown?
**Status: proposed by the Project Manager. The user approves.**
- **Gap:** a loader run that loses its database connection stays `running` forever (Stage 1 review of T-006, ROADMAP note on T-203). The monitoring page would then report "running" for a run that has died.
- **Options:** (a) show the stored status as it is; (b) the page shows a `running` row older than a fixed time as "Incomplete" and does not change the database; (c) the loader marks old `running` rows as `failed` when it starts. This changes the loader's behaviour and the contract.
- **Recommendation:** (b). It needs no change to the loader or the table, and it is easy to test with a seeded row. The Financial Analyst sets the time limit in T-301 (60 minutes is suggested, because a full run takes a few minutes). "Last successful update" (FR-036) counts only runs with status `success`.

### D-36: How many test cases?
**Status: open. The user decides.**
- **Conflict:** BRD 7.1 E asks for 10 to 20 test cases. Stage 1 has 15. Three pages and four instruments could easily add 10 or more.
- **Options:** (a) stay within 20: add five cases, TC-16 to TC-20. Each new page gets one case with several steps, and the new calculations, reads and loader series are added as new steps of TC-11, TC-13 and TC-15; (b) go above 20, because Stage 2a already goes beyond the specs (D-29).
- **Recommendation:** (a). It keeps to the BRD, and a case with several steps is as checkable as several cases.

### D-37: Uncommitted code in the working tree, and a fixed point for the submission
**Status: open. The user decides.**
- **Found on 2026-12-21:** the working tree has uncommitted changes to `analytics/models.py`, `ingestion/models.py`, `app/theme.py`, `app/market_overview.py`, `app/price_comparison.py` and `app/correlation_analysis.py`. They were made after the final Stage 1 run, did not go through a task, and were not reviewed. They:
  - add instruments that were not chosen or are explicitly not to be built: Dubai crude (`DUBAI`), Russell 2000, Gold and EUR/USD. Dow Jones appears as `DOW`;
  - give the Price Comparison start date a default value, through a new "Quick range" control (`cmp_range`). `CONTRACTS.md` section 6 requires that date to start empty, and TC-08 depends on that;
  - add a "Snapshot window" control (`overview_window`) to Market Overview that changes nothing shown except its caption, and a "Quick range" control (`corr_range`) to Correlation Analysis;
  - replace the containers `ui_lead_oil` and `ui_indices` with `ui_group_*`.
- **Likely effect (read from the code, not run):** `tests/unit/test_service.py` uses `DUBAI` as an example of an unknown symbol, so at least those cases would fail. TC-01 expects exactly five indicators, and TC-08 expects an empty start date. The suite was not run on this working tree.
- **Options:** (a) discard these code changes (each owner restores their own files from `HEAD`), so that Stage 2a starts from the reviewed Stage 1 code; (b) keep parts of them as ideas for the page proposals.
- **Recommendation:** (a). Nothing in them is approved, and the parts that fit Stage 2a (Dow Jones, grouped Market Overview) are planned in T-303 and T-307 anyway. The quick-range idea can go to "Future" in the roadmap.
- **Second question:** commit the Stage 1 documents that are still uncommitted (README, DEF-002 to DEF-005, the T-011 record, this file and the roadmap), then mark that commit with a Git tag such as `stage-1-submission`. **Recommendation:** yes. With no branch (D-26), the tag is the simplest way back to the submitted state. Committing and tagging need the user's go-ahead.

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
- [FRED DJIA](https://fred.stlouisfed.org/series/DJIA), [FRED NIKKEI225](https://fred.stlouisfed.org/series/NIKKEI225), [FRED DGS10](https://fred.stlouisfed.org/series/DGS10), [FRED DTWEXBGS](https://fred.stlouisfed.org/series/DTWEXBGS): series notes, copyright labels, units, history and latest observations, read on 2026-12-21 (D-30)
- [EIA copyrights and reuse](https://www.eia.gov/about/copyrights_reuse.php): EIA data is US government work in the public domain (D-24; not opened during the T-011 review)
- [EIA daily Brent](https://www.eia.gov/dnav/pet/hist/RBRTED.htm): release dates
- [Negative WTI price](https://datahub.io/datapressr/wti-went-negative): -$36.98 spot, a secondary source
- [EIA API v2 tutorial](https://www.oilpriceapi.com/blog/eia-api-python): route and series IDs, a third-party source
