# T-002: Shared contracts

- **Status:** done
- **Owner:** Project Manager
- **Stage:** 1
- **Major component:** no

## Objective
`docs/CONTRACTS.md` describes everything two parts of Stage 1 share, so each owner can build and test against it without asking the others.

## Requirements
TRD 6, TRD 9, TRD 11, TRD 12.3, FR-024 to FR-037, NFR-009, NFR-014, D-01, D-03, D-05, D-06, D-09, D-13, D-14, D-16 to D-21. Follows `docs/SEQUENCE_FLOW.md`, which the user approved on 2026-12-21.

## Dependencies
None. T-004 to T-009 build on it. `docs/METRICS.md` (T-003) holds the formulas the contract refers to.

## Expected deliverables
- `docs/CONTRACTS.md`

This file was added on 2026-12-21, after the contract was written, so that its QA check has a place to be recorded. Until then the roadmap said that T-002 had no task file.

## Acceptance criteria
- [ ] `CONTRACTS.md` has sections 1 to 7 (instruments, database, settings, loader, Analytics Service, pages, ports and commands), and the table at the top names who builds and who uses each section.
- [ ] Every widget key, container key and message text used in `tests/` matches a key, key pattern or text in section 6. Show the search and its result.
- [ ] Section 2 matches the database built in T-005, and section 5 matches `analytics/` as checked in T-007: name the QA rows in those tasks that show it, and list any difference.
- [ ] No formula is restated in a way that differs from `METRICS.md`; the contract refers to it.
- [ ] The "Changes" table has a row for every change made after the first version, each with the affected owners and the migration, and each decision it cites (D-19 to D-21) exists in `REQUIREMENTS_REVIEW.md`.
- [ ] Nothing in the contract describes a Stage 2 part (Kafka, dbt, Airflow, the monitoring page) as something Stage 1 builds.

---

## Proposed implementation
Not a major component.

## Handoff
**2026-12-21.** `docs/CONTRACTS.md` was written from `SEQUENCE_FLOW.md`, `METRICS.md` and `REQUIREMENTS_REVIEW.md`, and was changed four times after reviews of T-005 and T-006 (see its "Changes" table).

Checked while reviewing T-007 to T-009: a search of `tests/` for quoted strings starting with `overview_`, `cmp_`, `corr_` and `db_` found 48 keys. Each matches a key or a key pattern in section 6, such as `overview_{SYMBOL}_price` or `cmp_pair_{A}_{B}_coefficient`. None is missing.

**Not done:** an independent check. The Project Manager owns this document, so QA has to verify it.

## QA verification
*(QA Engineer.)*

Checked on 2026-12-21 with my own scripts, kept outside the repository, using `.venv\Scripts\python.exe` (run with `-I`). The database was `oil-stock-market-db-1` (PostgreSQL 17.12) on `127.0.0.1:5434`, with `DB_HOST` and `DB_PORT` set for the process. Every query ran in a `READ ONLY` transaction that was rolled back, so no data was written. No pytest run was made. Ports 5432 and 5433 were not contacted.

| Criterion | Result | Command and evidence |
|---|---|---|
| 1. Sections 1 to 7, and the table that names builders and users | Pass | `grep -n "^## " docs/CONTRACTS.md`: `1. Instruments`, `2. Database`, `3. Settings`, `4. Loader`, `5. Analytics Service`, `6. Pages`, `7. Ports and commands`, then `Changes`. The table at the top has one row per section, each with "Built by" and "Used by" filled in, for example `5. Analytics Service`: Financial Analyst / Frontend Developer, QA Engineer. |
| 2. Every key and message text in `tests/` matches section 6 | Pass | `check_keys.py` walks the AST of every `.py` file under `tests/`, collects each string literal and f-string that starts with `overview_`, `cmp_`, `corr_` or `db_`, or that looks like a page message, and matches it against the keys, key patterns (`{SYMBOL}`, `{A}`, `{B}` = one of the five symbols) and message texts in section 6. Numbers, dates and display names are treated as examples, as section 6 says. Result: `KEYS in tests: 48 distinct`, all OK (for example `cmp_pair_BRENT_SP500_coefficient` matches `cmp_pair_{A}_{B}_coefficient`, and f-string `overview_{symbol}_{part}` matches for all five parts: price, change, observation_date, collected_at, status). `TEXTS in tests: 17 distinct`, and 16 match a section 6 text, for example `Insufficient data for this window: 32 paired returns, at least 60 needed.` and `Period: 2025-01-02 to 2025-06-24. Paired returns: 120. Excluded pairs: 0. Unmatched dates: 7.` The 17th, `Market data is temporarily unavailable` (`tests/unit/test_service.py:341`), is not a page text. It is the message of `DatabaseUnavailableError` (section 5, from `analytics/service.py:200`). The page shows the section 6 text in `db_error` (`app/components.py:63`), and `tests/pages.py:23` checks that text. Headings and paths used by the tests (`Market Overview`, `Price Comparison`, `Correlation Analysis`, `/price_comparison`, `/correlation_analysis`) match the page table. The 48 keys match the handoff's count. |
| 3. Section 2 matches the database (T-005), section 5 matches `analytics/` (T-007) | Pass | **Rows that show it:** T-005 QA rows 2 (structure of both databases, `IDENTICAL`), 3 (`oil_app` rights), 4 (`oil_loader` rights) and 5 (unique key); T-007 QA row 1 (functions, types, errors, column order). **Checked again now:** `check_db.py` on `oil_stock` and `oil_stock_test` gives the same output for both. `raw.market_prices` has 8 columns with types, sizes and nullability as in the contract (only `currency` nullable). `meta.pipeline_runs` has 7 columns, defaults `0`, `ck_pipeline_runs_status` = running, success, failed. `meta.schema_migrations`: `name text` primary key, `applied_at` default `now()`. `uq_market_prices_symbol_date_source UNIQUE (symbol, observation_date, source)`. The view selects the 7 columns of the table unchanged. Rights: `oil_app` has SELECT on the view only; `oil_loader` has SELECT, INSERT and UPDATE on the two tables and USAGE on their sequences; neither has any right on `meta.schema_migrations`, nor CREATE on the database or on `public`, `raw`, `mart` or `meta`, nor TEMP. Data: 12568 rows = 12568 distinct (symbol, date), and 679 = 679 in the test database. 5 symbol-source pairs, 0 nulls in the six "no" columns of the view. `check_api.py` (introspection): 5 public service functions and 5 metrics functions with the contract signatures; 6 frozen dataclasses with fields in contract order; the error classes and `InsufficientDataError(29, 30).found/.required`; `INSTRUMENTS`, `MIN_PAIRED_RETURNS` 30, `ROLLING_WINDOWS` (30, 60, 90); `_CONNECT_TIMEOUT_SECONDS = 3`; no caching in `app/` or `analytics/`. A series with a repeated date makes all four metrics functions raise `ValueError` (D-21). **Differences:** none in what is shared. Notes, none of them a conflict: the catalog reports every view column as nullable, which is what D-20 describes; schema `public` exists (PostgreSQL's default) and the roles cannot create objects in it; `insufficient_reason` is written `Optional[Literal[...]]`, which is the same type as `Literal[...] \| None`. |
| 4. No formula restated differently from `METRICS.md` | Pass | `grep -nE "×\|Σ\|√\|r =\|return\(\|rebased\(\|age =\|> limit\|n - W\|Pearson\|percent\|round\|METRICS" docs/CONTRACTS.md` finds no formula, only references: lines 5, 154 ("Formulas, boundaries and rounding are in `METRICS.md`"), 174 and 276. I compared each rule that the contract states in words with METRICS: a value exactly at the age limit is current (section 9); percent units and no rounding (section 1); `change` None with one observation (section 3); period start and end are the first and last price used, and there is no period when n = 0 (section 8); `compare_prices` needs 2 shared dates from the base date on (section 4); 15 items = 10 pairs + diagonal (section 6); rolling needs `paired_returns` of at least `window` (section 7); `daily_returns` NaN for the first and excluded returns (section 2); a repeated date is an error (section 1). The display examples (`77.90 USD per barrel`, `-4.10 (-5.00%)`, `-54.98 (n/a)`, `+2.50%`, `0.60`) are the METRICS examples and formats. No difference. |
| 5. "Changes" table complete, with owners, migration and existing decisions | Pass | The table has 4 rows, each with "Affected" and "Migration" filled in. Rows 1 to 3 cite D-19, D-20 and D-21: `grep -n "^### D-" docs/REQUIREMENTS_REVIEW.md` shows all three (lines 74, 80, 86), each "Recorded in: `CONTRACTS.md` section 2", and the text is in section 2 (lines 75, 77, 91 to 93). Row 4 cites no decision. **Completeness:** `CONTRACTS.md` is not committed (`git status`: `??`), so git has no history of it. I searched `docs/` for every recorded contract change: the T-005 review lists three (D-19, D-20, D-21), and the T-006 review lists one (the start date for each symbol). That makes four, which matches the four rows and the handoff ("changed four times"). The T-007, T-008, T-009 reviews and DEF-001 each say "no contract change" or "Contract drift: none". A change that was never recorded anywhere cannot be found this way. |
| 6. No Stage 2 part described as built in Stage 1 | Pass | `grep -niE "kafka\|dbt\|airflow\|monitor\|stage 2\|dubai\|volatil\|staging" docs/CONTRACTS.md`: one line only, line 38: "`staging`, which has nothing in it until Stage 2 and is created then". The database has no `staging` schema (`mart,meta,public,raw`). There are five instruments and three pages, and no Kafka, dbt or Airflow command in section 7. |

**Extra checks (trying to break it):**
- Section 1 against the code: `SERIES` in `ingestion/models.py` and `INSTRUMENTS` in `analytics/models.py` hold the providers, series IDs, currencies, units, display names and age limits of section 1. `"EIA"` and `"FRED"` are assigned to symbols only in `ingestion/models.py` lines 20 to 24, which supports the D-21 claim.
- Section 4 against the code: `fetch_prices` (FRED and EIA) and `save_observations` have the contract signatures, `Observation` is frozen with `price: Decimal`, `SaveResult(inserted, updated)`.
- Section 3 and 7: `.env.example` has the 10 variable names of section 3 (key and password values empty, `LOADER_MAX_RETRIES` and `APP_TODAY` commented out). `docker-compose.yml` binds `127.0.0.1:${DB_PORT:-5434}:5432`.
- Keys in `app/` that are not in the contract: `ui_quote_{SYMBOL}` and `ui_pair_{A}_{B}`, which only wrap content for styling (`app/styles.css`). No test uses them, and the T-008 review already says they are not part of the contract.

**Not tested:** whether the contract ever changed without being recorded anywhere (there is no history to compare with); section 6 texts that no test uses, such as the "returns do not vary" message, were not checked in a browser here, because this criterion checks from the tests to the contract and the T-008 QA covered the pages.

**Verdict:** pass

## Review
*(Project Manager.)* Reviewed on 2026-12-21.

**Verdict: done.**

**I own this document, so QA's check is the independent one.** QA used its own scripts, read-only transactions on both databases, and introspection of the code, and did not reuse my key search. Its count of 48 keys agrees with mine.

| Criterion | Evidence | Accepted |
|---|---|---|
| 1. Sections 1 to 7 and the builders and users table | QA: all seven headings, then "Changes"; every row of the table filled in | yes |
| 2. Every key and message text in `tests/` matches section 6 | QA AST scan: 48 keys, all matching; 17 texts, 16 matching section 6. The 17th is the message of `DatabaseUnavailableError`, which belongs to section 5, see below. | yes |
| 3. Section 2 matches the database, section 5 matches `analytics/` | QA named the T-005 and T-007 rows and checked both databases and the code again: columns, types, nullability, keys, rights, signatures, dataclass field order, constants. No difference in what is shared. | yes |
| 4. No formula restated differently from `METRICS.md` | QA found only references, and compared every rule stated in words with the METRICS section it comes from | yes |
| 5. "Changes" table complete | Four rows, each with owners and migration; D-19 to D-21 exist. QA traced the four recorded changes in the reviews and found no other. QA states the limit: an unrecorded change cannot be found, because the document has no Git history yet. | yes |
| 6. No Stage 2 part described as built | One mention of `staging`, as empty until Stage 2; the database has no such schema | yes |

**The `DatabaseUnavailableError` message (QA side note).** `tests/unit/test_service.py:341` checks that the message is exactly `Market data is temporarily unavailable`, but section 5 only said the message has no technical details. The text is shared by the Analytics Service and the tests, so it is part of the contract. Options: (a) state the text in the contract; (b) loosen the test to check only that no technical detail appears. (b) changes a test after the final run, which would require repeating that run, and gains nothing. **Decision: (a).** On 2026-12-21 I added the exact text to `CONTRACTS.md` section 5, with a note that the page shows its own `db_error` text instead, and a fifth row in the "Changes" table. Affected: Financial Analyst and QA Engineer. Migration: none, because the code already raises this text and the test already checks it. No code, test or task changes are needed.

**Contract drift:** none between the contract and the code. The `ui_` keys stay outside the contract, as decided in the T-008 review.

**Follow-ups (do not block this task):** none. Once the work is committed, Git history makes future contract changes traceable, which closes the limit QA noted for criterion 5.
