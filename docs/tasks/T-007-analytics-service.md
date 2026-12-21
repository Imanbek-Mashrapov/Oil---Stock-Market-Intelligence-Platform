# T-007: Analytics Service

- **Status:** done
- **Owner:** Financial Analyst
- **Stage:** 1
- **Major component:** no

## Objective
The app gets every number from one tested module.

## Requirements
FR-015, FR-018, FR-019, FR-025, FR-030 to FR-034, FR-037, NFR-002, NFR-009, NFR-010, D-03, D-04, D-06, D-09

## Dependencies
T-003, T-005. Implements `CONTRACTS.md` section 5.

## Expected deliverables
- `analytics/models.py`, `analytics/metrics.py`, `analytics/service.py`
- Unit tests in `tests/unit/` (TC-11, TC-12)

## Acceptance criteria
- [ ] The functions, types and errors match the contract, including names and column order.
- [ ] Unit tests reproduce the worked examples and boundary cases in `METRICS.md` sections 2 to 9, and `python -m pytest tests/unit` passes without a database.
- [ ] The names of the TC-11 and TC-12 tests contain `tc11` and `tc12`. Running with `-k tc11` and `-k tc12` covers every step of those cases in `docs/testing/TEST_CASES.md`.
- [ ] On the test database, `compare_prices(["BRENT", "SP500"], 2024-01-02, 2024-02-15)` gives a coefficient that rounds to 0.60 and 32 paired returns. Ending on 2024-02-12 gives `None`, `too_few_pairs` and 29.
- [ ] On the test database, with today = 2025-07-01, `get_latest_prices` returns five items, and only WTI is `outdated`.
- [ ] With `DB_PORT` set to an unused port, each database function raises `DatabaseUnavailableError` within 5 seconds, and its message has no host, port or user name.
- [ ] `analytics/` does not import Streamlit or Requests, and `metrics.py` does not import a database driver or read environment variables.
- [ ] Each function takes less than 2 seconds on the full real dataset (NFR-002). If T-006 is not done yet, record this as not run and check it in T-010.

---

## Proposed implementation
*(Implementer, for major components.)* Approach, files, risks, and changes suggested to the acceptance criteria.
**Approved by the user:** no

## Handoff
**2026-12-21, second update: every check now ran against PostgreSQL 17.12** (Docker, 127.0.0.1:5434), as `oil_app` through `analytics/service.py`, the way the app calls it. The first update, kept below, ran on SQLite while Docker was down. Nothing was written to either database.

**DEF-001 fixed.** `analytics/service.py`, `compare_prices`: `pd.concat(series, axis=1, join="outer", sort=True)`. The sort order is now explicit; results are unchanged. Details and before/after runs are in `docs/testing/defects/DEF-001.md`. QA still has to retest it.

**Per acceptance criterion**

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 1 | Contract: functions, types, errors, names, column order | pass | Printed signatures of the 5 service and 5 metrics functions, and the field order of the 6 frozen dataclasses: all as in `CONTRACTS.md` section 5. `MIN_PAIRED_RETURNS = 30`, `ROLLING_WINDOWS = (30, 60, 90)`, instruments in standard order. On PostgreSQL, `Comparison.prices` has columns `['BRENT', 'SP500']`, a sorted `observation_date` index without a time zone, and `float64` values. |
| 2 | Unit tests reproduce `METRICS.md` and pass without a database | pass | `python -m pytest tests/unit -q`: `160 passed in 9.18s`. With `-W error::DeprecationWarning`: `160 passed in 9.23s`. |
| 3 | `-k tc11` and `-k tc12` | pass | `4 passed, 156 deselected` and `2 passed, 158 deselected` |
| 4 | `compare_prices` on `oil_stock_test` | pass | 2024-01-02 to 2024-02-15: coefficient `0.6000000010423919` (0.60), 32 paired returns, period 2024-01-02 to 2024-02-15, 0 excluded, 0 unmatched. Ending 2024-02-12: `None`, `too_few_pairs`, 29. |
| 5 | `get_latest_prices`, today = 2025-07-01 | pass | Five items in standard order. Only WTI is `outdated` (2025-06-10, 21 days). BRENT 2025-06-24 (7 days), SP500, NASDAQ and VIX 2025-06-30 (1 day). |
| 6 | Unused port gives `DatabaseUnavailableError` within 5 s, no host, port or user in the message | pass | `DB_PORT=5499` (nothing listening): the 4 database functions raised it in 2.03, 2.07, 2.04 and 2.07 s. Message `'Market data is temporarily unavailable'`, no host, port or user, no chained exception. The technical error went to the log. |
| 7 | No Streamlit or Requests in `analytics/`; no driver or environment in `metrics.py` | pass | After `import analytics.service`, no `streamlit` or `requests` module is loaded. `grep` finds no `psycopg`, `os`, `environ` or `getenv` in `metrics.py`. |
| 8 | Each function under 2 s on the full real dataset (NFR-002) | pass | `oil_stock`, 12568 rows, 2017-01-03 to 2026-12-18, full range, 3 runs each. Slowest single call 0.076 s (`get_correlations`). `compare_prices` with all 5 symbols at most 0.070 s, `get_latest_prices` at most 0.032 s, rolling WTI/VIX windows 30, 60, 90 at most 0.046 s. |

**The open checks of the first update**
- [x] Both queries work in PostgreSQL as `oil_app`, in their original text with `= ANY(...)`: the latest-two query returned 10 rows and the price query 679 rows on `oil_stock_test`.
- [x] Types from PostgreSQL: `str, date, Decimal, str, str, datetime`; `collected_at` has the time zone `Etc/UTC`. `LatestPrice.collected_at` comes out as `2025-07-01 06:00:00+00:00`.
- [x] The two criteria on the test database: see rows 4 and 5.
- [x] Real errors become `DatabaseUnavailableError` with the same safe message, each in at most 0.03 s: a wrong password (`password authentication failed`), a permission error (a query on `raw.market_prices`, where `oil_app` has no `USAGE` on schema `raw`), and a database without the mart (`DB_NAME=postgres`, `UndefinedTable`). `oil_app` also has no `INSERT` on `mart.fact_market_prices`.
- [x] NFR-002: see row 8.

**Independent recalculation with plain pandas.** The mart was read directly as `oil_app`. Returns were calculated after aligning each pair on its common dates, without the non-positive pairs, then `numpy.corrcoef`.
- `oil_stock_test`, 2024-01-02 to 2025-06-30: the 15 matrix values differ by at most 4.4e-16, and every `paired_returns` matches. Rolling BRENT/SP500 and WTI/VIX, windows 30, 60 and 90: every point present, largest difference 1.8e-15 against `corrcoef` per window. Pandas `rolling().corr()` itself is 4.0e-12 away from `corrcoef`, so it is not used as the reference.
- `oil_stock`, full range: the 10 pairs differ by at most 3.3e-16, and every `paired_returns` matches.
- No duplicate (symbol, date) in either mart. The only non-positive price in `oil_stock` is WTI on 2020-04-20 (-36.98), so every WTI pair has 2 excluded pairs, as `METRICS.md` section 2 expects.
- Real-data values look reasonable: SP500/NASDAQ +0.95, SP500/VIX -0.72, NASDAQ/VIX -0.71, BRENT/WTI +0.69, oil against stocks +0.09 to +0.17.

**Not run here:** the integration, UI and end-to-end tests, because they reseed `oil_stock_test`. `docs/testing/defects/DEF-001.md` records `tests/integration` passing after the fix. The checks above used temporary scripts that are not in the repository.

---

**2026-12-21, first update: all code is written. Nothing has run against PostgreSQL yet,** because Docker was down. See "Open checks".

**Files:** `analytics/__init__.py` (empty), `analytics/models.py`, `analytics/metrics.py`, `analytics/service.py`, `tests/unit/test_metrics.py`, `tests/unit/test_service.py`. In `METRICS.md`, the D-04 and D-06 wording in section 10 and two sentences in section 8.

**Tests**

```
> .venv/Scripts/python -m pytest tests/unit -q
........................................................................ [ 45%]
........................................................................ [ 90%]
................                                                         [100%]
160 passed in 9.07s
```

This includes the loader's unit tests. `-k tc11` selects 4 tests, `-k tc12` selects 2 and `-k extra` selects 3 (no variation twice, and an instrument without prices).

**Other checks, with temporary scripts that are not in the repository**
- **On `db/test_data/market_prices.csv`, through SQLite instead of PostgreSQL:**
  - `compare_prices(["BRENT", "SP500"], 2024-01-02, 2024-02-15)` gave 0.600000001 and 32 paired returns. Ending on 2024-02-12 gave no coefficient, `too_few_pairs` and 29.
  - With today = 2025-07-01, `get_latest_prices` returned five items, and only WTI was `outdated` (21 days).
  - All 15 matrix values and the 30, 60 and 90 rolling lines differed from plain pandas by at most 1.1e-15.
- **Unused port:** each database function raised `DatabaseUnavailableError` after about 2 seconds. A wrong port value and an unknown host gave the same error.
- **Deliberate breaks:** 12 in `metrics.py` and `models.py` and 16 in `service.py`, one at a time. Each made the tests fail.

**Open checks, once the database runs** (all closed in the second update above)
- [ ] Both queries work in PostgreSQL as `oil_app`. SQLite needed `= ANY(...)` rewritten as `IN (...)`, so the original text has not run.
- [ ] PostgreSQL returns the expected types: `date`, `Decimal`, and `collected_at` with a time zone.
- [ ] The two acceptance criteria on the test database give the numbers above.
- [ ] A real password or permission error becomes `DatabaseUnavailableError`.
- [ ] Each function takes less than 2 seconds on the full real dataset (NFR-002, after T-006).

**Known limits**
- Run the tests with `python -m pytest`, as in `CONTRACTS.md`. Plain `pytest` cannot import `analytics` unless the pytest settings contain `pythonpath = .`.
- An invalid `APP_TODAY` raises `ValueError` from `get_today`.
- The 3 seconds limit only the connection. A query that hangs after connecting has no time limit.
- `service.py` uses `load_env`, `require` and `SettingsError` from `db/connection.py`, but opens its own connection, because `connect` there waits 5 seconds and the contract says 3.
- For a no-variation case in the database, use a flat price. Steady growth does not count once prices are rounded to 6 decimals.

## QA verification
*(QA Engineer.)*

Checked independently on 2026-12-21, about 00:20 to 00:30 UTC. Python was `.venv\Scripts\python.exe`, and the database was PostgreSQL 17.12 in `oil-stock-market-db-1` on `127.0.0.1:5434`, reached as `oil_app` through `analytics/service.py`. My check scripts are outside the repository. No data was written. Expected values come from `METRICS.md` and from my own recalculation of the data file (see T-004 QA), not from this code's output.

| Criterion | Result | Command and evidence |
|---|---|---|
| Functions, types and errors match the contract, including names and column order | Pass | `inspect.signature` of the 5 service and 5 metrics functions: names, parameters and return types as in `CONTRACTS.md` section 5. All 6 dataclasses are frozen, with fields in contract order, for example `CorrelationStats`: coefficient, insufficient_reason, period_start, period_end, paired_returns, excluded_pairs, unmatched_dates. `DatabaseUnavailableError` and `InsufficientDataError` subclass `AnalyticsError`; `InsufficientDataError(29, 30)` has `.found` 29 and `.required` 30. `INSTRUMENTS` is in standard order with display names and 12/12/5/5/5 days. `MIN_PAIRED_RETURNS` 30, `ROLLING_WINDOWS` (30, 60, 90). On `oil_stock_test`, `compare_prices(["SP500", "BRENT"], ...)` (reversed input) returns the pair as BRENT, SP500 and `prices` columns `['BRENT', 'SP500']`, with index `observation_date`, no time zone, sorted, `float64`. `get_correlations` gives 15 items. `ValueError` for one symbol, a repeated symbol, an unknown symbol, reversed dates and window 45. `InsufficientDataError(0, 2)` for the gap 2024-02-16 to 2025-01-01, and `(32, 60)` for a window of 60 on Part A. |
| Unit tests reproduce `METRICS.md` sections 2 to 9 and pass without a database | Pass | `DB_PORT=5998 python -m pytest tests/unit -q` (nothing listens on 5998): `160 passed in 9.02s`. With `-W error::DeprecationWarning -W error::FutureWarning`: `160 passed in 9.05s`. The test data in `tests/unit/test_metrics.py` are the METRICS examples (for example `WTI_2020`, `BRENT_2024`, and cycles 10/-10/20/0 and 30/-10/10/-30 repeated 8 times), and the expected values are written in from that document. |
| `-k tc11` and `-k tc12` cover every step of those cases | Pass | `-k tc11 -v`: `4 passed, 156 deselected`, covering TC-11 step 1 (`returns_example_2a`), step 2 (`that_is_shown_example_5b`: 0.60, 32, 0, 0), step 3 (`details_example_5a`: `too_few_pairs`, 4, 1 unmatched, 2024-01-10 to 2024-01-17) and step 4 (`alignment_order_example_5a`: one value 0.60 on 2024-01-17). `-k tc12 -v`: `2 passed, 158 deselected`, covering steps 1 and 2 (NaN on 2020-04-17, -20 and -21, +50.0 on -22) and steps 3 and 4 (1 pair, 2 excluded, 0 unmatched, 2020-04-21 to 2020-04-22, `too_few_pairs`). |
| On the test database, BRENT/SP500 2024-01-02 to 2024-02-15 gives 0.60 and 32; ending 2024-02-12 gives `None`, `too_few_pairs`, 29 | Pass | `DB_NAME=oil_stock_test python check_t007.py testdb`: coefficient `0.6000000010423919` (`0.60`), n 32, excluded 0, unmatched 0, period 2024-01-02 to 2024-02-15; base 2024-01-02, changes +296.76 / -56.61. Ending 2024-02-12: `None too_few_pairs 29`. |
| With today = 2025-07-01, `get_latest_prices` returns five items and only WTI is `outdated` | Pass | Same run: BRENT current 2025-06-24 (7 days) 72.08; WTI **outdated** 2025-06-10 (21 days) 68.66; SP500, NASDAQ and VIX current 2025-06-30 (1 day). `collected_at` is `2025-07-01 06:00:00+00:00`, UTC. |
| With `DB_PORT` on an unused port, each database function raises `DatabaseUnavailableError` within 5 s, with no host, port or user in the message | Pass | `DB_PORT=5997 python check_t007.py unavailable` (5997 checked closed): `get_latest_prices` 2.05 s, `compare_prices` 2.03 s, `get_correlations` 2.06 s, `get_rolling_correlation` 2.06 s. Message `'Market data is temporarily unavailable'`, with none of `5997`, `127.0.0.1`, `localhost`, `oil_app`, `psycopg` or `password`, and `__cause__` and `__context__` are both `None`. |
| `analytics/` does not import Streamlit or Requests; `metrics.py` has no database driver or environment access | Pass | After `import analytics.service, analytics.metrics`: `streamlit loaded: False`, `requests loaded: False`. `grep -nE "streamlit\|requests" analytics/*.py`: none. `grep -nE "psycopg\|^import os\|environ\|getenv\|dotenv\|load_env" analytics/metrics.py`: none. Imports of `metrics.py`: dataclasses, datetime, numpy, pandas, `analytics.models`. |
| Each function under 2 s on the full real dataset (NFR-002) | Pass | `DB_NAME=oil_stock python check_t007.py speed`, read only, with nothing else running. `oil_stock` has 12568 rows, range 2017-01-01 to today, 3 calls each: `get_latest_prices` max 0.059 s; `compare_prices` with all 5 max 0.129 s; `get_correlations` max 0.138 s; rolling BRENT/SP500 window 30 max 0.037 s; rolling WTI/VIX window 90 max 0.044 s. |

**The DEF-001 change** (`analytics/service.py`, line 81, `sort=True`) is in place. The full suite after it raised no warning (`TEST_EXECUTION_REPORT.md`, section 11).

**Verdict:** pass

## Review
*(Project Manager.)* Reviewed on 2026-12-21.

**Verdict: done.**

**What I read:** this file, `analytics/service.py` (the queries, `_query`, and line 81 with the DEF-001 change), the module sizes of `analytics/` (94, 140 and 200 lines), the imports of every package in the project, and `docs/testing/defects/DEF-001.md`. The implementer's checks and QA's checks were made separately, with separate scripts, on the same PostgreSQL 17.12 container, and they agree.

| Criterion | Evidence | Accepted |
|---|---|---|
| 1. Functions, types, errors as in the contract | Handoff row 1 and QA row 1: signatures, frozen dataclasses in contract order, error classes, constants, column order of `Comparison.prices`, reversed input returned in standard order | yes |
| 2. Unit tests reproduce `METRICS.md` and pass without a database | QA: `DB_PORT=5998 python -m pytest tests/unit -q`, `160 passed`, also with deprecations as errors. The test data are the METRICS examples. | yes |
| 3. `-k tc11` and `-k tc12` cover every step | QA mapped each test to each step: `4 passed` and `2 passed`. My collection run shows the same counts. | yes |
| 4. 0.60 and 32; ending 2024-02-12 gives `None`, `too_few_pairs`, 29 | Both handoff and QA on `oil_stock_test`: `0.6000000010423919`, 32; `None too_few_pairs 29` | yes |
| 5. Five items, only WTI `outdated` | Both: WTI 21 days, the others 1 or 7 days | yes |
| 6. Unused port gives `DatabaseUnavailableError` within 5 s, safe message | QA on port 5997: 2.03 to 2.06 s for all four database functions; the message holds no host, port, user or driver name, and no chained exception. The technical error goes only to the log. | yes |
| 7. No Streamlit or Requests; no driver or environment in `metrics.py` | QA: module check after import, and searches. My own import list of `analytics/` agrees. | yes |
| 8. Each function under 2 s on the full real data | QA on `oil_stock` (12568 rows): slowest 0.138 s | yes |

**DEF-001:** the fix (`sort=True` at line 81) is in place, is the only change to product code since the first full run, and QA retested and closed it (DEF-001 "Retest"). `pytest.ini` now fails any test on a `DeprecationWarning` or `FutureWarning` from project code, so a repeat would be caught.

**Contract drift:** none. The open checks of the first update (types from PostgreSQL, `= ANY(...)` in its original text, the real errors) were all run on PostgreSQL in the second update.

**Scope and stack:** in scope. pandas, numpy and psycopg only. No caching, as the contract says.

**Follow-ups (do not block this task)**
- **numpy is imported directly** by `analytics/metrics.py` but is not pinned in `requirements.txt`; it only arrives through pandas. Pinning it belongs to T-001 (Data Engineer), and is recorded there.
- **A query that hangs after connecting has no time limit** (handoff, known limits). Not a Stage 1 requirement, and the queries are small. Logged under "Follow-ups after Stage 1" in the roadmap.
