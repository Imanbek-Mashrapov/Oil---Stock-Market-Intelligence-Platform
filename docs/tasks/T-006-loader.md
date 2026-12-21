# T-006: Loader for FRED and EIA

- **Status:** done
- **Owner:** Data Engineer
- **Stage:** 1
- **Major component:** no

## Objective
Real prices get into PostgreSQL, and running the loader again never creates duplicates.

## Requirements
FR-001, FR-002, FR-004 to FR-006, FR-010, FR-012, FR-013, NFR-003 to NFR-007, D-01, D-05, D-13, D-17

## Dependencies
T-005. Implements `CONTRACTS.md` section 4.

## Expected deliverables
- `ingestion/` with `python -m ingestion.load`
- Unit tests in `tests/unit/` using recorded responses (TC-15)
- `LOADER_MAX_RETRIES` in `.env.example`, commented out

## Acceptance criteria
- [ ] With real keys and an empty `oil_stock`, `python -m ingestion.load` exits with 0. A query shows all five symbols, the first dates in January 2017, and one source per symbol as in the contract.
- [ ] Running it again right away leaves the same row count. The new row in `meta.pipeline_runs` has status `success`.
- [ ] WTI on 2020-04-20 is stored as -36.98.
- [ ] Unit tests show that a FRED `"."` is skipped, an EIA text price becomes a number, network errors, 429 and 5xx are retried and then raise `ProviderError`, and other 4xx errors are not retried.
- [ ] Unit tests show 4 requests by default, 1 request with `LOADER_MAX_RETRIES=0`, and an error that names the variable when its value is invalid.
- [ ] The names of the TC-15 tests contain `tc15`, and `python -m pytest tests/unit -k tc15` covers every step of TC-15 in `docs/testing/TEST_CASES.md`.
- [ ] With a wrong `EIA_API_KEY`, the three FRED symbols still load, the exit code is 1, and the run is `failed` and names `BRENT` and `WTI`.
- [ ] In that failed run, the key appears in neither the output nor `error_message`.
- [ ] `python -m pytest tests/unit` passes without internet access.

---

## Proposed implementation
*(Implementer, for major components.)* Approach, files, risks, and changes suggested to the acceptance criteria.
**Approved by the user:** no

## Handoff
**State on 2026-12-21: every criterion run, against PostgreSQL 17.12 in Docker where a database is needed, and passed.** No code changes were needed. The first part below is the earlier work without a database; the run against the database follows it.

**Files:** `ingestion/` (`models.py`, `client.py`, `fred.py`, `eia.py`, `store.py`, `load.py`), `tests/unit/test_loader.py`, `tests/unit/responses/`.

**Commands run**

| Check | Result |
|---|---|
| Unit tests with all network connections blocked | `160 passed`, of which 56 are selected by `-k tc15` |
| `LOADER_MAX_RETRIES=abc python -m ingestion.load` | `LOADER_MAX_RETRIES must be a whole number of 0 or more, but it is 'abc'`, exit code 1 |
| `python -m ingestion.load` with no database | `event=run_aborted`, exit code 1 |

Live data from 2017-01-01, fetched with `fetch_prices` and not stored:

| Symbol | Source | Rows | First | Last |
|---|---|---|---|---|
| BRENT | EIA | 2526 | 2017-01-03 | 2026-12-15 |
| WTI | EIA | 2494 | 2017-01-03 | 2026-12-15 |
| SP500 | FRED | 2504 | 2017-01-03 | 2026-12-17 |
| NASDAQ | FRED | 2506 | 2017-01-03 | 2026-12-18 |
| VIX | FRED | 2538 | 2017-01-03 | 2026-12-17 |

WTI on 2020-04-20 arrives as -36.98. With a wrong key the live errors are `EIA request failed: HTTP 403` and `FRED request failed: HTTP 400`, without the key.

**Run against PostgreSQL** (container `oil-stock-market-db-1`, `127.0.0.1:5434`, after `python -m db.setup`, see T-005)

| # | Criterion | Result |
|---|---|---|
| 1 | Real load into an empty `oil_stock`, exit code 0, five symbols, first dates January 2017, one source each | Pass |
| 2 | Second run: same row count, new run `success` | Pass |
| 3 | WTI 2020-04-20 = -36.98 | Pass |
| 4 to 6 | Unit tests, TC-15 | Pass (160 passed, 56 with `-k tc15`) |
| 7 | Wrong `EIA_API_KEY`: FRED still loads, exit code 1, run `failed` naming BRENT and WTI | Pass |
| 8 | Key in neither output nor `error_message` | Pass |
| 9 | Unit tests without internet | Pass |

Before the first run, `oil_stock` had 0 prices and 0 runs. I reset its sequences (see T-005).

**1. First run**

```
> python -m ingestion.load
time=2026-12-20T23:51:44Z level=INFO run=1 symbol=BRENT status=success from=2017-01-01 fetched=2526 inserted=2526 updated=0
time=2026-12-20T23:51:45Z level=INFO run=1 symbol=WTI status=success from=2017-01-01 fetched=2494 inserted=2494 updated=0
time=2026-12-20T23:51:47Z level=INFO run=1 symbol=SP500 status=success from=2017-01-01 fetched=2504 inserted=2504 updated=0
time=2026-12-20T23:51:47Z level=INFO run=1 symbol=NASDAQ status=success from=2017-01-01 fetched=2506 inserted=2506 updated=0
time=2026-12-20T23:51:48Z level=INFO run=1 symbol=VIX status=success from=2017-01-01 fetched=2538 inserted=2538 updated=0
time=2026-12-20T23:51:48Z level=INFO run=1 status=success inserted=12568 updated=0
exit=0   (7 seconds)
```

`SELECT symbol, string_agg(DISTINCT source, ','), count(*), min(observation_date), max(observation_date), currency, unit FROM raw.market_prices GROUP BY symbol`

```
 symbol | sources | rows | first      | last       | currency | unit
 BRENT  | EIA     | 2526 | 2017-01-03 | 2026-12-15 | USD      | barrel
 WTI    | EIA     | 2494 | 2017-01-03 | 2026-12-15 | USD      | barrel
 SP500  | FRED    | 2504 | 2017-01-03 | 2026-12-17 | null     | index_points
 NASDAQ | FRED    | 2506 | 2017-01-03 | 2026-12-18 | null     | index_points
 VIX    | FRED    | 2538 | 2017-01-03 | 2026-12-17 | null     | index_points
 total_rows 12568, distinct (symbol, observation_date) 12568, rows in mart.fact_market_prices 12568
```

**2. Second run right away**

```
rows before run 2=12568
time=2026-12-20T23:52:19Z level=INFO run=2 symbol=BRENT status=success from=2026-11-15 fetched=22 inserted=0 updated=0
time=2026-12-20T23:52:19Z level=INFO run=2 symbol=WTI status=success from=2026-11-15 fetched=21 inserted=0 updated=0
time=2026-12-20T23:52:20Z level=INFO run=2 symbol=SP500 status=success from=2026-11-17 fetched=22 inserted=0 updated=0
time=2026-12-20T23:52:21Z level=INFO run=2 symbol=NASDAQ status=success from=2026-11-18 fetched=22 inserted=0 updated=0
time=2026-12-20T23:52:21Z level=INFO run=2 symbol=VIX status=success from=2026-11-17 fetched=23 inserted=0 updated=0
time=2026-12-20T23:52:21Z level=INFO run=2 status=success inserted=0 updated=0
exit=0
rows after run 2=12568
```

The start dates are 30 days before each symbol's last stored date (D-13).

**3. Negative price**

```
 symbol | observation_date | price      | source
 WTI    | 2020-04-17       |  18.310000 | EIA
 WTI    | 2020-04-20       | -36.980000 | EIA
 WTI    | 2020-04-21       |   8.910000 | EIA
```

**7. Wrong EIA key.** To prove that FRED really still loads, I first prepared the data as `postgres`: deleted the FRED rows from 2026-12-10 on (`DELETE 19`, 12549 rows left), and set SP500 on 2026-12-01 from 7404.200000 to 1. The wrong key was set for this one process only; `.env` was not changed.

```
> EIA_API_KEY=<deliberately wrong value> python -m ingestion.load
time=2026-12-20T23:52:51Z level=ERROR run=3 symbol=BRENT status=failed error='EIA request failed: HTTP 403'
time=2026-12-20T23:52:51Z level=ERROR run=3 symbol=WTI status=failed error='EIA request failed: HTTP 403'
time=2026-12-20T23:52:52Z level=INFO run=3 symbol=SP500 status=success from=2026-11-09 fetched=28 inserted=6 updated=1
time=2026-12-20T23:52:53Z level=INFO run=3 symbol=NASDAQ status=success from=2026-11-09 fetched=29 inserted=7 updated=0
time=2026-12-20T23:52:53Z level=INFO run=3 symbol=VIX status=success from=2026-11-09 fetched=29 inserted=6 updated=0
time=2026-12-20T23:52:53Z level=INFO run=3 status=failed inserted=19 updated=1
exit=1
```

The 19 deleted rows came back and the changed SP500 price was corrected (`updated=1`, back to 7404.200000).

**8. Key check.** A script read the real keys from `.env` with `dotenv_values` and searched for them with `in`, printing only true or false. Searched: the output of all runs above and `error_message` of every run.

```
run 3 status=failed error_message='BRENT: EIA request failed: HTTP 403; WTI: EIA request failed: HTTP 403'
real EIA key:  set=True  -> found in run 1, 2, 3 output: False, False, False; in run 3 error_message: False; in any error_message: False
real FRED key: set=True  -> found in run 1, 2, 3 output: False, False, False; in run 3 error_message: False; in any error_message: False
wrong EIA key: set=True  -> found in run 1, 2, 3 output: False, False, False; in run 3 error_message: False; in any error_message: False
'api_key' substring in any output or error_message: False
```

**After the test:** one normal run, so that the latest run is a success and the data is complete.

```
time=2026-12-20T23:53:20Z level=INFO run=4 status=success inserted=0 updated=0
exit=0
total_rows 12568, SP500 2026-12-01 = 7404.200000

 id | status  | rows_inserted | rows_updated | error_message
  1 | success |         12568 |            0 |
  2 | success |             0 |            0 |
  3 | failed  |            19 |            1 | BRENT: EIA request failed: HTTP 403; WTI: EIA request failed: HTTP 403
  4 | success |             0 |            0 |
```

**4 to 6 and 9. Unit tests**

```
> python -m pytest tests/unit -q
160 passed in 9.48s
> python -m pytest tests/unit -q -k tc15
56 passed, 104 deselected in 0.59s
> python -m pytest tests/unit -q -p nonet      (a plugin that refuses every connection and name lookup not to 127.0.0.1, ::1 or localhost)
nonet: blocked attempts = 0
160 passed in 9.09s
```

A separate check confirmed that the plugin really blocks: a connection to `api.stlouisfed.org:443` raised `network blocked for api.stlouisfed.org`. The plugin lived in a temporary folder and is not part of the project.

**Left for QA:** the container is running and healthy. `oil_stock` holds 12568 real rows and runs 1 to 4.

**Notes**
- An empty `LOADER_MAX_RETRIES` counts as not set, so the default of 3 applies.
- The pauses are 1, 2 and 4 seconds and keep doubling if more retries are set.
- If the database stops during a run, the run cannot be updated and stays `running`. The error is in the log and the exit code is 1.
- In the recorded FRED response the prices are made up. The EIA response is real.

## QA verification
*(QA Engineer.)*

Checked on 2026-12-21 with my own commands, `.venv\Scripts\python.exe`, PostgreSQL 17.12 on `127.0.0.1:5434`. So as not to empty the real data in `oil_stock`, the database criteria ran in a scratch database `oil_stock_qa`, created with `DB_NAME=oil_stock_qa python -m db.setup` (same migration and roles) and dropped afterwards (`DROP DATABASE`; only `oil_stock` and `oil_stock_test` remain). `oil_stock` was not changed: 12568 rows, runs 1 to 4 as in the handoff, last run `success`.

| Criterion | Result | Command and evidence |
|---|---|---|
| 1. Real load into an empty database: exit 0, five symbols, first dates January 2017, one source each | Pass | Before: 0 prices, 0 runs. `DB_NAME=oil_stock_qa python -m ingestion.load`: exit 0 in 6 s, `run=1 status=success inserted=12568 updated=0`. Query: BRENT EIA 2526 2017-01-03..2026-12-15 USD barrel; WTI EIA 2494 2017-01-03..2026-12-15; SP500 FRED 2504 2017-01-03..2026-12-17 null index_points; NASDAQ FRED 2506 ..2026-12-18; VIX FRED 2538 ..2026-12-17. Total 12568, distinct (symbol, date) 12568, view 12568. `md5` of all rows equals that of `oil_stock` (`5bac6d8a...`). |
| 2. Second run right away: same count, run `success` | Pass | Run 2: exit 0, `from=2026-11-15` (BRENT, WTI) etc., `inserted=0 updated=0`; count 12568; `meta.pipeline_runs` id 2 `success`, finished. |
| 3. WTI 2020-04-20 = -36.98 | Pass | Scratch: `WTI 2020-04-17 18.310000`, `2020-04-20 -36.980000`, `2020-04-21 8.910000`, source EIA. `oil_stock`: `2020-04-20 -36.980000`. |
| 4. Unit tests: FRED `.` skipped, EIA text price, retries, `ProviderError`, other 4xx not retried | Pass | `python -m pytest tests/unit -q`: 160 passed. Read `tests/unit/test_loader.py`: `test_tc15_fred_missing_value_is_skipped` (exact list of 2 prices, none for 2025-01-03), `test_tc15_eia_text_price_becomes_a_number_and_may_be_negative` (`Decimal`), `TestRetries` for 429, 500, 503, connection error and timeout (recover after 2 requests; give up after 4 with `ProviderError`), `test_tc15_other_4xx_is_not_retried` for 400, 401, 403, 404 (1 request, no pause). |
| 5. 4 requests by default, 1 with `LOADER_MAX_RETRIES=0`, error naming the variable | Pass | `test_tc15_number_of_retries_can_be_set` (`0`->1, `1`->2, `5`->6, empty->4), `test_tc15_invalid_number_of_retries_stops_the_loader` (`-1`, `2.5`, `many`, space). Also run for real: `-1`, `1.5`, `abc`, `+3`, ` 3`, `3 `, `0x3` and the Arabic digit `٣` each printed `LOADER_MAX_RETRIES must be a whole number of 0 or more, but it is '...'`, exit 1, and created no run row. |
| 6. TC-15 tests named `tc15`, cover every step | Pass | `python -m pytest tests/unit -q -k tc15`: `56 passed, 104 deselected`. Steps 1 and 2: the two tests in criterion 4 plus `test_tc15_null_value_is_skipped` (EIA `"82.00"` + null -> 1 observation). Step 3: `test_tc15_recovers[503]`. Step 4: `gives_up...[429]` (4 requests). Step 5: `gives_up...[503]` and `[connection]`. Step 6: `other_4xx...[400]`. Step 7: `assert_no_key` on errors and logs in each. |
| 7. Wrong `EIA_API_KEY`: FRED still loads, exit 1, run `failed` naming BRENT and WTI | Pass | In the scratch DB first, as `postgres`: deleted FRED rows from 2026-12-10 (`DELETE 19`, 12549 left) and set SP500 2026-12-01 from 7404.200000 to 1. `EIA_API_KEY=<wrong value> python -m ingestion.load`: BRENT and WTI `EIA request failed: HTTP 403`; SP500 `inserted=6 updated=1`, NASDAQ `inserted=7`, VIX `inserted=6`; `status=failed inserted=19 updated=1`, exit 1. Count back to 12568, SP500 2026-12-01 back to 7404.200000. Run 3: `failed`, `BRENT: EIA request failed: HTTP 403; WTI: EIA request failed: HTTP 403`. |
| 8. Key in neither output nor `error_message` | Pass | Script (keys loaded with `load_env`, only true/false printed) searched the output of all four runs and `error_message` of all runs for the real EIA and FRED keys, both wrong keys and the text `api_key`: every result `False`. |
| 9. Unit tests without internet | Pass | My own plugin `qa_nonet` (scratchpad, not in the project) refuses every connection and name lookup not to 127.0.0.1, ::1 or localhost: `python -m pytest tests/unit -q -p qa_nonet`: `160 passed`, `blocked attempts = 0`. Proof that it blocks: a connection to `api.stlouisfed.org:443` raised `qa_nonet: name lookup blocked for api.stlouisfed.org`. |

**Extra checks (try to break it):**
- Wrong `FRED_API_KEY` (scratch DB): BRENT and WTI `success`; SP500, NASDAQ, VIX `FRED request failed: HTTP 400` (no retry); run 4 `failed`, `SP500: ...; NASDAQ: ...; VIX: FRED request failed: HTTP 400`; exit 1; key not found (criterion 8).
- Two loaders at once into the emptied scratch DB: both exit 0; run 1 `inserted=12568`, run 2 `inserted=0 updated=0`; 12568 rows, 12568 distinct keys; both runs `success`.
- `DB_PORT` unset or empty falls back to 5434 (see T-005).

Not tested: the database stopping during a run (the handoff says the run then stays `running`; this is a known limit, not a criterion).

**Verdict:** pass

## Review
*(Project Manager.)* Reviewed on 2026-12-21.

**Verdict: done.**

**What I read:** `ingestion/models.py`, `client.py`, `store.py`, `load.py`, and the signatures in `fred.py` and `eia.py`, alongside the handoff and the QA table. A separate SQL check on 2026-12-21 matches the handoff: `oil_stock` has 12568 rows for the five symbols from 2017-01-03, WTI is -36.98 on 2020-04-20, and the runs are 1 `success`, 2 `success` 0/0, 3 `failed` naming BRENT and WTI, and 4 `success`.

| Criterion | Evidence | Accepted |
|---|---|---|
| 1. Real load into an empty database | Implementer in `oil_stock`, QA again in an empty scratch database: exit 0, five symbols from 2017-01-03, one source each as in CONTRACTS section 1. QA's `md5` of all rows equals that of `oil_stock`. | yes |
| 2. Second run | `inserted=0 updated=0`, 12568 rows before and after, run `success`. The start dates are 30 days back, as D-13 says. | yes |
| 3. WTI -36.98 | Shown in both databases | yes |
| 4. Parsing and retries | QA read the named tests: `.` skipped, text becomes `Decimal`, 429/5xx/network errors retried then `ProviderError`, 400/401/403/404 not retried | yes |
| 5. Number of requests and invalid setting | 4 by default, 1 with `0`. Eight invalid values each give an error naming `LOADER_MAX_RETRIES` and create no run row. | yes |
| 6. TC-15 | `-k tc15`: 56 tests. QA mapped each of the 7 steps in `TEST_CASES.md` to a named test. | yes |
| 7. Wrong EIA key | QA deleted 19 FRED rows and changed one price first, so the test proves FRED really loaded and updated: 19 inserted, 1 updated, exit 1, run `failed` naming BRENT and WTI | yes |
| 8. No key in output | True/false search for the real and wrong keys and for `api_key` in all output and every `error_message`: all false | yes |
| 9. No internet | 160 passed with a plugin that blocks all connections that are not local, and a check that the plugin really blocks | yes |

**Contract drift:** none. The three functions, `Observation`, `SaveResult` and `ProviderError` match CONTRACTS section 4. `save_observations` leaves the commit to the caller. The upsert changes `price` and `collected_at` only when the price differs (D-13). The currency, unit and provider live only in `SERIES`, as section 1 requires.

**Scope and stack:** in scope. Requests and psycopg only.

**Follow-ups (do not block this task)**
- Known limit: if the database stops during a run, the run row stays `running`. Stage 1 shows no run history, so nothing a user sees depends on it. This is noted for T-203 (Airflow run history) in Stage 2.
- The start date is worked out per symbol. A symbol with no rows starts at 2017-01-01 even when other symbols have rows. This is a reasonable reading of CONTRACTS section 4, and I have added it to the contract text so nobody has to guess.
