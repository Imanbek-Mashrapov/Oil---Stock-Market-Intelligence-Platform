# Test Execution Report

The official Stage 1 test run, following the plan in [TEST_STRATEGY.md](TEST_STRATEGY.md), section 5.

**Result: pass.** All 15 test cases and the four extra checks passed. The final full run had 174 passed, 0 failed and 0 skipped. TC-03 passed three times in a row. One low-severity defect was found ([DEF-001](defects/DEF-001.md)); it was fixed and closed after retest (sections 10 and 11). No critical or high defect was found.

**Retest, 2026-12-21:** DEF-001 was fixed, retested and closed. The full run after the fix had 174 passed, 0 failed, 0 skipped and no warnings. See section 10. Sections 1 to 9 are the record of the original run and are unchanged.

**Final run, 2026-12-21, 00:43 to 00:46 UTC:** this run came after T-003, T-004, T-007, T-008 and T-009 passed their QA checks, on code that has not changed since. It had 174 passed, 0 failed, 0 skipped and no warnings, and TC-03 passed 3 of 3 times. No new defect was found. See section 11.

## 1. Run details

| | |
|---|---|
| Date | 2026-12-21, from 00:02 to 00:10 UTC |
| Commit | `9829587f25f581ec8ee5e46d2d482a60cea7fae5` (`git rev-parse HEAD`). **The working tree is not committed:** the app, the Analytics Service, the loader, the database setup and the tests are untracked files, and `docs/REQUIREMENTS_REVIEW.md` and `docs/ROADMAP.md` are modified. The run tested the files on disk, not this commit. |
| Computer | Windows 11 Pro 10.0.26300 |
| Python | 3.11.5, in the project's `.venv` |
| Libraries | pytest 9.2.0, pytest-html 4.2.0, pytest-metadata 3.1.1, selenium 4.55.0, streamlit 1.68.0, plotly 7.2.0, pandas 3.1.2, numpy 2.4.6, psycopg 3.3.10 (with psycopg-binary 3.3.10), requests 2.34.2, python-dotenv 1.2.4 |
| Database | PostgreSQL 17.12 (Debian 17.12-1.pgdg13+1), image `postgres:17`, container `oil-stock-market-db-1` on `127.0.0.1:5434`. Docker 29.1.3, Docker Compose 2.40.3. Test database `oil_stock_test`, 679 rows from `python -m db.seed_test_data`. |
| Browser | Google Chrome 159.0.8154.112, headless, window 1366 x 1000 |
| Driver | ChromeDriver 159.0.8154.112, from the Selenium Manager cache |
| HTML report | `tests/reports/report.html`, written by the final full run (not committed) |

## 2. What was run, in order

| # | Command | Result |
|---|---|---|
| 1 | `python -m pytest -rA -W default` (full run, with a list of every test) | `174 passed, 1 warning in 99.58s`, exit code 0 |
| 2 | `python -m pytest tests/e2e`, three times in a row | `1 passed` each time, see section 4 |
| 3 | Manual check of the app on the real data, port 8501 | 58 of 58 checks passed, see section 5 |
| 4 | Speed of the Analytics Service and of Market Overview on the real data | All within the limits, see section 6 |
| 5 | Manual check: database stopped, then started again | Clear message, then the data came back without restarting the app, see section 7 |
| 6 | `python -m pytest` (the **final full run**) | `174 passed, 1 warning in 95.68s (0:01:35)`, exit code 0. No test failed, was skipped or raised an error. No screenshot of a failure was saved. |

The warning in runs 1 and 6 is [DEF-001](defects/DEF-001.md). After the final run, `oil_stock_test` held the 679 rows of the fixed data again (TC-14 restores them), and ports 8501 to 8503 were free.

## 3. Results of the test cases

Every result below is from the final full run (row 6) and is the same in run 1.

| ID | Title | Tests | Result |
|---|---|---|---|
| TC-01 | Market Overview opens and shows all five indicators | `tests/ui/test_market_overview.py::test_tc01_market_overview_shows_five_indicators` | Pass |
| TC-02 | Each indicator shows its observation date and collection time | `tests/ui/test_market_overview.py::test_tc02_dates_and_collection_times` | Pass |
| TC-03 | Complete main flow, steps 1 to 16 | `tests/e2e/test_main_flow.py::test_tc03_complete_main_flow` | Pass, and 3 of 3 runs in a row |
| TC-04 | The displayed correlation and number of observations match the known values | `tests/ui/test_price_comparison.py::test_tc04_correlation_matches_known_value` | Pass |
| TC-05 | Correlation Analysis shows the matrix, and changing the window updates the rolling chart | `tests/ui/test_correlation_analysis.py::test_tc05_matrix_and_rolling_window` | Pass |
| TC-06 | Only one instrument selected: the app asks for two | `tests/ui/test_price_comparison.py::test_tc06_one_instrument_is_not_enough` | Pass |
| TC-07 | Fewer than 30 paired returns: a warning appears instead of a number | `tests/ui/test_price_comparison.py::test_tc07_too_few_returns_give_a_warning` | Pass |
| TC-08 | Incomplete or empty date range: a clear message, no crash | `tests/ui/test_price_comparison.py::test_tc08_wrong_dates_give_a_clear_message` | Pass |
| TC-09 | Old data is marked as outdated | `tests/ui/test_market_overview.py::test_tc09_old_data_is_marked_as_outdated` | Pass |
| TC-10 | Database unavailable: a clear message without technical details | `tests/ui/test_database_unavailable.py::test_tc10_database_unavailable` | Pass |
| TC-11 | Returns and correlation match worked examples | 4 tests in `tests/unit/test_metrics.py`: `test_tc11_returns_example_2a`, `test_tc11_correlation_arithmetic_and_alignment_order_example_5a`, `test_tc11_correlation_details_example_5a`, `test_tc11_correlation_that_is_shown_example_5b` | Pass, 4 of 4 |
| TC-12 | A negative oil price produces no return and is counted as excluded | 2 tests in `tests/unit/test_metrics.py`: `test_tc12_negative_price_gives_no_return_example_2b`, `test_tc12_negative_price_is_counted_as_excluded_example_5c` | Pass, 2 of 2 |
| TC-13 | The service returns the right rows from PostgreSQL, aligned by date | `tests/integration/test_database_reads.py::test_tc13_service_returns_aligned_rows` | Pass |
| TC-14 | Loading the same data twice creates no duplicates | `tests/integration/test_loading_twice.py::test_tc14_loading_twice_creates_no_duplicates` | Pass |
| TC-15 | Missing FRED values and API errors are handled | 56 tests in `tests/unit/test_loader.py` whose names contain `tc15` | Pass, 56 of 56 |

**The four extra checks**

| Extra check | Tests | Result |
|---|---|---|
| An instrument without prices | `tests/unit/test_service.py::test_extra_instrument_without_prices_is_no_data` | Pass |
| Returns that do not vary | `tests/unit/test_metrics.py::test_extra_no_variation_is_insufficient_data[0]` and `[1]` | Pass, 2 of 2 |
| The same instrument chosen twice on Correlation Analysis | `tests/ui/test_correlation_analysis.py::test_extra_same_instrument_twice` | Pass |
| The health address of the app | `tests/integration/test_app_health.py::test_extra_health_endpoint` | Pass |

The other 95 of the 174 tests are further unit tests of the calculations, the service and its settings. All passed.

### TC-10, step 5

An earlier version of TC-10 had a step 5 that needed a working database. It was removed when the tests were written, while no database was available. Now that one exists, I decided **not to restore it** in the automated case:

- The removed step's exact text is no longer available. `TEST_CASES.md` is not yet in Git, so it has no history.
- A step that needs a working database does not fit TC-10's design. The case runs a second copy of the app that looks for the database on port 5999, where nothing listens. To see data there, a database would have to appear on that port, or the project's database would have to be stopped and started during the automated run. TC-10's precondition, CONTRACTS section 7 and the T-009 criterion all rule this out ("No database is stopped"). It would also disturb the other tests, which use the same database in the same session.
- What such a step would show is covered elsewhere. TC-01 to TC-09 and TC-03 show the data with a working database. The manual check in section 7 shows that the app recovers by itself once the database is back. That was a real outage of the project database on 5434, run once by hand, outside the automated run.

If the Project Manager wants recovery to be a formal test case, it should be a new manual case, not part of TC-10.

## 4. TC-03 three times in a row

`python -m pytest tests/e2e`, run three times, one directly after the other, starting at 00:03:50 UTC.

**Run 1**
```
============================= test session starts =============================
platform win32 -- Python 3.11.5, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\User\Desktop\oil_stock_market
configfile: pytest.ini
plugins: anyio-4.16.0, html-4.2.0, metadata-3.1.1
collected 1 item

tests\e2e\test_main_flow.py .                                            [100%]

- Generated html report: file:///C:/Users/User/Desktop/oil_stock_market/tests/reports/report.html -
============================= 1 passed in 10.96s ==============================
```

**Run 2**
```
============================= test session starts =============================
platform win32 -- Python 3.11.5, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\User\Desktop\oil_stock_market
configfile: pytest.ini
plugins: anyio-4.16.0, html-4.2.0, metadata-3.1.1
collected 1 item

tests\e2e\test_main_flow.py .                                            [100%]

- Generated html report: file:///C:/Users/User/Desktop/oil_stock_market/tests/reports/report.html -
============================= 1 passed in 10.85s ==============================
```

**Run 3**
```
============================= test session starts =============================
platform win32 -- Python 3.11.5, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\User\Desktop\oil_stock_market
configfile: pytest.ini
plugins: anyio-4.16.0, html-4.2.0, metadata-3.1.1
collected 1 item

tests\e2e\test_main_flow.py .                                            [100%]

- Generated html report: file:///C:/Users/User/Desktop/oil_stock_market/tests/reports/report.html -
============================= 1 passed in 10.74s ==============================
```

## 5. The app on the real data

The app was started with `python -m streamlit run app/main.py --server.address 127.0.0.1 --server.port 8501 --server.headless true`, without `APP_TODAY`, so today was the current UTC date, 2026-12-21. It read `oil_stock`, which held 12568 real prices from FRED and EIA (2017-01-03 to 2026-12-18). The last loader run was `success`.

A Selenium script in headless Chrome checked the pages, using the project's own page helpers (`tests/pages.py`). The expected values were calculated beforehand with SQL in `oil_stock`, following `METRICS.md` sections 3, 4, 5, 7, 8 and 9, and not read from the app. **58 of 58 checks passed.** The script was run twice with the same result.

**Market Overview: all five indicators**

| Instrument | Price | Change | Observation date | Collection time | Status |
|---|---|---|---|---|---|
| Brent | `83.33 USD per barrel` | `-0.95 (-1.13%)` | `2026-12-15` | `2026-12-20 23:51 UTC` | `Current` (6 days, limit 12) |
| WTI | `77.73 USD per barrel` | `-1.46 (-1.84%)` | `2026-12-15` | `2026-12-20 23:51 UTC` | `Current` (6 days, limit 12) |
| S&P 500 | Matched the database (value not reproduced, D-05) | Points not reproduced (D-05), `(+3.19%)` | `2026-12-17` | `2026-12-20 23:52 UTC` | `Current` (4 days, limit 5) |
| NASDAQ Composite | Matched the database (value not reproduced, D-05) | Points not reproduced (D-05), `(+1.92%)` | `2026-12-18` | `2026-12-20 23:52 UTC` | `Current` (3 days, limit 5) |
| VIX | Matched the database (value not reproduced, D-05) | Points not reproduced (D-05), `(-14.26%)` | `2026-12-17` | `2026-12-20 23:52 UTC` | `Current` (4 days, limit 5) |

Each value matched exactly. The S&P 500, NASDAQ and VIX price levels and changes in points are not reproduced here because the index values may not be published (D-05). The sidebar had the three links. There was no `db_error` and no program error.

**Price Comparison: the main flow** with Brent and S&P 500, 2026-01-02 to 2026-12-18, and Compare:

| Item | Shown, and as calculated |
|---|---|
| `cmp_summary` | `Base date: 2026-01-02. Last shared date: 2026-12-15. Unmatched dates: 11.` |
| `cmp_change_BRENT`, `cmp_change_SP500` | `+34.45%`, `+0.51%` |
| `cmp_pair_BRENT_SP500_coefficient` | `-0.29` (SQL: -0.2925) |
| `cmp_pair_BRENT_SP500_details` | `Period: 2026-01-02 to 2026-12-15. Paired returns: 236. Excluded pairs: 0. Unmatched dates: 11.` |
| `cmp_chart` | Two lines, Brent and S&P 500, with 237 points each, both at 100 on 2026-01-02 and at 134.45 and 100.51 on 2026-12-15 |

**Correlation Analysis** with its start values: Brent, S&P 500, 2025-12-21 to 2026-12-21, window 30.

| Item | Shown, and as calculated |
|---|---|
| `corr_pair_coefficient` | `-0.29` (SQL: -0.2886) |
| `corr_pair_details` | `Period: 2025-12-22 to 2026-12-15. Paired returns: 242. Excluded pairs: 0. Unmatched dates: 12.` |
| `corr_rolling_summary`, window 30 | `Window: 30 paired returns. Windows: 213. Latest value: -0.20.` |
| Window 60 | `Window: 60 paired returns. Windows: 183. Latest value: -0.14.` |
| Window 90 | `Window: 90 paired returns. Windows: 153. Latest value: -0.18.` |
| `corr_matrix` | 5 x 5, `1.00` on the diagonal, symmetric, no `n/a`. Brent with S&P 500 is `-0.29`, the same as the pair. |
| `corr_rolling_chart` | A line is drawn |

**Screenshots**
- `docs/testing/screenshots/real-data-market-overview.png`
- `docs/testing/screenshots/real-data-price-comparison.png`
- `docs/testing/screenshots/real-data-correlation-analysis.png`

These three screenshots are kept locally, outside Git, because they show real index values (D-05).

Seen in the screenshots: the chart axes have titles ("Rebased price (base date = 100)", "Observation date", "Correlation (no unit)"), and every line has a name in the legend.

## 6. Speed (NFR-001, NFR-002)

Measured on the real data in `oil_stock` (12568 rows), with nothing else running: no tests, and no other browser or app.

**NFR-002: each Analytics Service function in less than 2 seconds.** Five calls in a row in a new Python process, timed with `time.perf_counter`. The first call includes opening the first database connection. The ranges are the longest possible, 2017-01-01 to today.

| Call | First | Min | Median | Max | Limit |
|---|---|---|---|---|---|
| `get_latest_prices(today)` | 0.036 s | 0.026 s | 0.030 s | 0.036 s | 2 s |
| `compare_prices` for all five, 2017-01-01 to today | 0.063 s | 0.058 s | 0.076 s | 0.116 s | 2 s |
| `compare_prices` for Brent and S&P 500, 2017-01-01 to today | 0.047 s | 0.027 s | 0.027 s | 0.047 s | 2 s |
| `get_correlations`, 2017-01-01 to today (15 items) | 0.062 s | 0.059 s | 0.061 s | 0.062 s | 2 s |
| `get_rolling_correlation` Brent and S&P 500, 2017-01-01 to today, window 30 | 0.039 s | 0.027 s | 0.027 s | 0.039 s | 2 s |
| Same, window 90 | 0.030 s | 0.030 s | 0.030 s | 0.032 s | 2 s |

**NFR-001: Market Overview loads within 3 seconds.** Six loads, each in a new headless Chrome. The time runs from the request for `http://127.0.0.1:8501/` until all five statuses have text and the page has finished running.

| Load | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Seconds | 0.564 | 0.612 | 0.695 | 0.639 | 0.616 | 0.656 |

Min 0.564 s, median 0.628 s, max 0.695 s, against a limit of 3 s. Both requirements are met.

## 7. Other checks

| Check | Result |
|---|---|
| Database stopped (`docker compose stop db`) while the real-data app runs on 8501 | Market Overview, Price Comparison (after Compare) and Correlation Analysis each showed `Market data is temporarily unavailable. Please try again later.` No program error. None of `5434`, `127.0.0.1`, `oil_app`, `psycopg`, `Traceback` or `OperationalError` was on the page. |
| Database started again (`docker compose up -d --wait db`), page opened again, app not restarted | Brent `83.33 USD per barrel` was shown again, without `db_error`. Afterwards: `oil_stock` 12568 rows, last run `success`. |
| Secrets in the logs | The app logs of 8501, 8502 and 8503 were searched for the three database passwords and the two API keys, printing only true or false: none was found. |

## 8. Defects

| ID | Title | Severity | Owner | Status |
|---|---|---|---|---|
| [DEF-001](defects/DEF-001.md) | pandas deprecation warning in `compare_prices` (`analytics/service.py`, line 81) | Low | Financial Analyst | open at the time of this run; closed after the retest in section 10 |

No fixed defect is waiting for a retest.

## 9. Not covered

- The run tested an uncommitted working tree. A run on a clean clone of a commit has not been done.
- Browsers other than Chrome, other window sizes, and mobile screens (out of scope, TEST_STRATEGY section 2).
- The setup from the README by another person (NFR-010, NFR-012, NFR-016): the README is T-011.
- A fresh `docker compose up` on an empty volume. The existing volume was kept, and `docker compose down -v` was not run.
- Speed was measured on one computer with one user. No load testing (out of scope).
- The chart lines are checked from Plotly's data in the browser, not from the pixels. Chart labels were checked by eye in the three screenshots only.

## 10. Retest: DEF-001

Run on 2026-12-21, between about 00:10 and 00:20 UTC, on the same computer, libraries, database container (`oil-stock-market-db-1`, `127.0.0.1:5434`), browser and driver as in section 1. The only product change is `analytics/service.py`, line 81, which now passes `sort=True` to `pd.concat`. The working tree is still not committed.

| # | Command | Result |
|---|---|---|
| R1 | `python -m pytest tests/integration -k tc13 -W default -q` (the defect's own step) | `1 passed, 2 deselected in 0.60s`, no warnings summary |
| R2 | `python -m pytest -W error::DeprecationWarning tests/unit tests/integration -q` | `163 passed in 11.60s` |
| R3 | `python -m pytest -W default tests/unit tests/integration -q` | `163 passed in 11.77s`, no warnings summary |
| R4 | `python -m pytest` (full run, `pytest.ini` as in the original run) | `174 passed in 96.82s (0:01:36)`, exit code 0. 0 failed, 0 skipped, 0 errors, no warnings summary. |
| R5 | `python -m pytest` (**final full run**, with the `filterwarnings` entry below) | `174 passed in 97.73s (0:01:37)`, exit code 0. 0 failed, 0 skipped, 0 errors, no warnings summary. No screenshot of a failure was saved. |

In pandas 3.1.2, `Pandas4Warning` is a subclass of `DeprecationWarning`, not of `FutureWarning`, so R2 uses `DeprecationWarning`. A separate script with pandas only confirmed that R2's filter does catch the old call: without `sort=True` it raised `Pandas4Warning`; with it there was no warning and the dates were in ascending order. Details are in [DEF-001](defects/DEF-001.md), section "Retest".

After R5, no Python, Streamlit or ChromeDriver process from the run was left running.

### Decision: deprecation warnings from project code fail the suite

**Added** to `pytest.ini`:
```
filterwarnings =
    error::DeprecationWarning:(analytics|app|db|ingestion)(\.|$)
    error::FutureWarning:(analytics|app|db|ingestion)(\.|$)
```

Why: DEF-001 was only found by reading the warnings summary of a green run. With this entry, the same mistake makes a test fail.

What it covers, and what it does not:
- The last field matches the module that a warning is attributed to. pandas attributes its deprecation warnings to the caller's line, so a deprecated call in `analytics`, `app`, `db` or `ingestion` becomes an error.
- Warnings raised inside a third-party library, and attributed to the library itself, stay warnings and do not fail the run. Other warning classes (for example `PendingDeprecationWarning`, which pandas uses for pandas 5 changes) also stay warnings.
- `FutureWarning` is included because pandas has used it for most of its deprecations, and still has a `PandasFutureWarning` class.
- The test code in `tests/` is not included.
- The Streamlit app runs in a separate process during the UI tests, so this entry does not apply to code that runs only inside the app. Such code is covered only when a unit or integration test calls it in the test process.
- A `-W` option on the command line still overrides the entry for one run.

How it was checked:
- The full suite passes with it (R5).
- A test file outside the project, run with the project's `pytest.ini`, emitted three `DeprecationWarning`s: one attributed to `analytics.service`, one to `pandas.core.x` and one to `analytics_extra`. Only the first failed (`1 failed, 2 passed, 2 warnings`). The other two stayed warnings.
- A second check outside the project used a package named `analytics` that made the old `pd.concat` call (no `sort`), and a package that raised warnings inside itself. With the same two lines, the old call failed with `Pandas4Warning`, and the library's own `DeprecationWarning` and `FutureWarning` stayed warnings (`1 failed, 1 passed, 2 warnings`).

## 11. Final run

The final run that the T-010 review asked for. It was made on the code after every fix, once the tasks that T-010 depends on had passed their QA checks. Sections 1 to 10 are unchanged.

### Before the run

| Condition from the T-010 review | State |
|---|---|
| T-007, T-008 and T-009 each have a QA verdict of pass | Yes, on 2026-12-21. T-003 and T-004 were checked too. All five are now `in-review`, waiting for the Project Manager. |
| DEF-001 fixed, retested and closed | Yes, see section 10 and [DEF-001](defects/DEF-001.md) |
| Defects from QA of T-007, T-008 or T-009 retested first | None was found |

**Code under test:** the same files as in section 10. The SHA-256 of all 44 code, configuration and data files in `analytics/`, `app/`, `db/`, `ingestion/`, `tests/`, `pytest.ini` and `.streamlit/` was the same at the start of the QA checks (about 00:15 UTC) and just before the run. A temporary test file that showed the failure screenshot (T-009) was deleted before both hash lists were made. The commit is still `9829587f25f581ec8ee5e46d2d482a60cea7fae5`, with the same uncommitted working tree as in section 1.

**Environment:** as in section 1:
- Windows 11 Pro 10.0.26300, Python 3.11.5
- pytest 9.2.0, pytest-html 4.2.0, selenium 4.55.0, streamlit 1.68.0, plotly 7.2.0, pandas 3.1.2, psycopg 3.3.10 (checked again)
- PostgreSQL 17.12 in `oil-stock-market-db-1` on `127.0.0.1:5434`
- Chrome and ChromeDriver 159.0.8154.112, headless

Before the run, nothing listened on 8501 to 8504, and no other app, browser or test was started during it.

### Commands

| # | Command | Time (UTC) | Result |
|---|---|---|---|
| F1 | `python -m pytest -rA`, with outside network blocked (`SE_OFFLINE=true`, `HTTP_PROXY` and `HTTPS_PROXY` set to `http://127.0.0.1:9`, `NO_PROXY=127.0.0.1,localhost`), for T-009 | 00:41:35 to 00:43:11 | `174 passed in 95.57s (0:01:35)`, exit code 0, no warnings summary |
| F2 | `python -m pytest` (**final full run**) | 00:43:21 to 00:44:58 | `174 passed in 95.74s (0:01:35)`, exit code 0. 0 failed, 0 skipped, 0 errors, **no warnings summary**. No failure screenshot was saved. |
| F3 | `python -m pytest tests/e2e`, run 1 | 00:44:58 | `1 passed in 10.69s` |
| F4 | `python -m pytest tests/e2e`, run 2 | 00:45:09 | `1 passed in 10.79s` |
| F5 | `python -m pytest tests/e2e`, run 3 | 00:45:21 | `1 passed in 10.97s` |

**No warning from project code:** F2 printed no warnings summary. With the `filterwarnings` entry from section 10, a `DeprecationWarning` or `FutureWarning` from `analytics`, `app`, `db` or `ingestion` would have failed a test.

**Results of the cases:** the same tests as in section 3 passed in F2: TC-01 to TC-15 and the four extra checks, 174 tests in all.

**HTML report:** `tests/reports/report.html` is from F2. It says "174 tests took 00:01:36." and lists 174 results `Passed`. Each `pytest` command rewrites this file, so the F2 report was copied aside after F2 and put back after F5.

### TC-03 three times in a row (F3 to F5)

**Run 1**
```
============================= test session starts =============================
platform win32 -- Python 3.11.5, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\User\Desktop\oil_stock_market
configfile: pytest.ini
plugins: anyio-4.16.0, html-4.2.0, metadata-3.1.1
collected 1 item

tests\e2e\test_main_flow.py .                                            [100%]

- Generated html report: file:///C:/Users/User/Desktop/oil_stock_market/tests/reports/report.html -
============================= 1 passed in 10.69s ==============================
```

**Run 2**
```
============================= test session starts =============================
platform win32 -- Python 3.11.5, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\User\Desktop\oil_stock_market
configfile: pytest.ini
plugins: anyio-4.16.0, html-4.2.0, metadata-3.1.1
collected 1 item

tests\e2e\test_main_flow.py .                                            [100%]

- Generated html report: file:///C:/Users/User/Desktop/oil_stock_market/tests/reports/report.html -
============================= 1 passed in 10.79s ==============================
```

**Run 3**
```
============================= test session starts =============================
platform win32 -- Python 3.11.5, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\User\Desktop\oil_stock_market
configfile: pytest.ini
plugins: anyio-4.16.0, html-4.2.0, metadata-3.1.1
collected 1 item

tests\e2e\test_main_flow.py .                                            [100%]

- Generated html report: file:///C:/Users/User/Desktop/oil_stock_market/tests/reports/report.html -
============================= 1 passed in 10.97s ==============================
```

### After the run

| Check | Result |
|---|---|
| `oil_stock_test`: row count and MD5 over every row of `raw.market_prices`, read only | `679\|e6759719b90258ceaab1eeceab838e42`, the same as before F1. TC-14 restored the data. |
| `oil_stock` (real data), the same fingerprint | `12568\|8deef3a2d2d6474fabf2121900dc445b`, the same as before. `meta.pipeline_runs` still has 4 rows. |
| Database container | Start time `2026-12-21T00:07:50Z` before and after, status `healthy`. No test stopped it. |
| Processes | No Streamlit app on 8501 to 8504 and no ChromeDriver left running |

### Defects

No new defect was found in the QA checks of T-003, T-004, T-007, T-008 and T-009, or in this run. DEF-001 is closed (section 10). No defect is open, and no fixed defect is waiting for a retest.

### Not repeated, and not covered

- The real-data check (section 5) and the speed check (section 6) were not repeated for T-010. `app/` and the queries in `analytics/service.py` have not changed except for DEF-001. Separate measurements were made during the QA checks of T-007 and T-008:
  - service functions on `oil_stock`: at most 0.138 s
  - Market Overview: 0.53 to 1.64 s, the slowest being the first load after the app starts
- The test that refuses a database name without `_test` was run with the made-up name `qa_guard_check`. The permission settings of this session blocked running the tests with `TEST_DB_NAME=oil_stock`.
- The run without internet (F1) blocked outside traffic through proxy settings and Selenium Manager's offline mode. The computer was not physically disconnected.
- Everything listed in section 9 still applies:
  - no run on a clean clone of a commit
  - Chrome only
  - no setup from the README by another person
  - no fresh volume
