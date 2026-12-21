# T-008: Three Streamlit pages

- **Status:** done
- **Owner:** Frontend Developer
- **Stage:** 1
- **Major component:** no

## Objective
The user interface that the sequence flow describes and Selenium tests.

## Requirements
FR-024 to FR-034, FR-037, NFR-001, NFR-013 to NFR-015, TRD 9, UC-001 to UC-003

## Dependencies
T-005, T-007. Implements `CONTRACTS.md` section 6.

## Expected deliverables
- `app/main.py` and the three pages in `app/`

## Acceptance criteria
- [ ] The app starts with the command in the contract, and each page opens at its own address with the right heading.
- [ ] Every widget and container key in section 6 exists on its page, checked in the browser against the test database.
- [ ] Each case in the messages table shows its exact text. The handoff has a screenshot of TC-06 to TC-10. The test data cannot produce `No data available` or `the returns do not vary`, so check those two texts with a temporary stand-in for the service result.
- [ ] The main flow on the test database shows `0.60` and `Paired returns: 32` for Brent and S&P 500 from 2024-01-02 to 2024-02-15.
- [ ] Changing `corr_window` from 30 to 60 changes the rolling chart and `corr_rolling_summary`.
- [ ] Pointing at a matrix cell shows the two names, the value and the details line of that pair, also for a cell with `n/a`.
- [ ] Every chart has a title, axis labels with units, and its time period. The rebased chart says that the base date is 100. Each instrument keeps one color everywhere.
- [ ] Both analysis pages say that correlation does not prove cause, and that nothing here is investment advice.
- [ ] A loading indicator appears while data is fetched, and Market Overview loads within 3 seconds (NFR-001), with the measured time recorded.
- [ ] `app/` contains no SQL, no metric formula, and no call to FRED or EIA.

---

## Proposed implementation
*(Implementer, for major components.)* Approach, files, risks, and changes suggested to the acceptance criteria.
**Approved by the user:** no

## Handoff
**2026-12-21, second check: every criterion run against PostgreSQL 17.12 on 127.0.0.1:5434. No app code changed.**

**How it was checked**
- One app at a time on 8501, started from the project folder with the contract command plus `--server.headless true`. Settings were given to that process only; `.env` was not opened or changed:
  - `DB_NAME=oil_stock_test`, `APP_TODAY=2025-07-01` for the exact values of the fixed data
  - `DB_NAME=oil_stock`, no `APP_TODAY`, for real FRED and EIA prices and today's date
  - `DB_PORT=5997` (nothing listens there) for TC-10
- Headless Chrome through Selenium 4.55.0 at 1366 px. The narrow layout was checked with a 390 x 844 px viewport set through Chrome's device emulation, because headless Chrome does not make a window narrower than about 500 px.
- The browser scripts reuse `tests/pages.py` read-only. They and their screenshots are temporary and not in the repository.
- No data was written to either database. The app role can only read.

```
check_testdb.py   (oil_stock_test, APP_TODAY=2025-07-01)    117 passed, 0 failed
check_states.py   (stand-in texts, 2 s delay, DB_PORT=5997)  29 passed, 0 failed
check_real.py real (oil_stock, today 2026-12-21)            11 passed, 0 failed
check_real.py test (oil_stock_test, timing only)             1 passed, 0 failed
```

| Criterion | Result | Evidence |
|---|---|---|
| Start command and addresses | Pass | App healthy after 1.2 s each time. `/` has `h1` `Market Overview`, `/price_comparison` has `Price Comparison`, `/correlation_analysis` has `Correlation Analysis`. Sidebar links: `Market Overview`, `Price Comparison`, `Correlation Analysis`. |
| Keys of section 6 | Pass | All 25 `overview_*` keys with exact text; `cmp_instruments`, `cmp_start_date`, `cmp_end_date`, `cmp_compare`, `cmp_chart`, `cmp_summary`, `cmp_change_*`, `cmp_pair_*_coefficient`, `_details`, `_message`, `cmp_message`; `corr_instrument_a`, `corr_instrument_b`, `corr_start_date`, `corr_end_date`, `corr_window`, `corr_matrix`, `corr_pair_coefficient`, `corr_pair_details`, `corr_pair_message`, `corr_rolling_chart`, `corr_rolling_summary`, `corr_rolling_message`, `corr_message`; `db_error`. With four instruments all 6 `cmp_pair_*_details` and 4 `cmp_change_*` keys exist. |
| Message texts | Pass | Exact: TC-06 `Select at least two instruments to compare.`; TC-07 `Insufficient data for Brent and S&P 500: 29 paired returns, at least 30 needed.` (2024-01-02 to 2024-02-12, both pages); TC-08 `Select both a start date and an end date.`, `The start date must be on or before the end date.` (both pages), `Not enough shared data for this selection. Choose other dates or instruments.` (2024-02-16 to 2025-01-01); TC-09 `Outdated: 21 days old, limit 12 days` for WTI, `Current` for the others; TC-10 `Market data is temporarily unavailable. Please try again later.` on all three pages (on Price Comparison only after Compare), with the heading and sidebar and no results, with no `5997`, `127.0.0.1`, `oil_app`, `psycopg`, `Traceback`, `password` or `OperationalError` on the page; `Insufficient data for this window: 32 paired returns, at least 60 needed.`; `Select two different instruments.` Stand-in: the real service read PostgreSQL and only its result was changed (VIX to `no_data`, Brent and S&P 500 to `no_variation`): `No data available` with no other VIX value, and `Insufficient data for Brent and S&P 500: the returns do not vary.` on both pages. |
| Main flow | Pass | Brent and S&P 500, 2024-01-02 to 2024-02-15: `0.60`; `Period: 2024-01-02 to 2024-02-15. Paired returns: 32. Excluded pairs: 0. Unmatched dates: 0.`; `Base date: 2024-01-02. Last shared date: 2024-02-15. Unmatched dates: 0.`; `+296.76%`, `-56.61%`. Same `0.60` and details on Correlation Analysis. |
| Window 30 to 60 | Pass | `Window: 30 paired returns. Windows: 91. Latest value: 0.80.` becomes `Window: 60 paired returns. Windows: 61. Latest value: 0.22.`; chart points 91 to 61, last point 0.799 to 0.219, title `Rolling correlation, 60 paired returns`. 90 gives `Windows: 31. Latest value: -0.12.` |
| Matrix hover | Pass | Real mouse over the cell. `Brent and S&P 500` / `-0.27` / `Period: 2025-01-02 to 2025-06-24. Paired returns: 120.` / `Excluded pairs: 0. Unmatched dates: 7.` Also VIX x NASDAQ and WTI x WTI. `n/a` cells (2024-01-02 to 2024-02-15): `Brent and WTI` / `n/a` / `Period: none. Paired returns: 0.` / `Excluded pairs: 0. Unmatched dates: 33.`, and two more. Stand-in `no_variation` cell shows `n/a` with its details. |
| Chart titles, axes, period, colors | Pass | Rebased: `Prices rebased to 100 on 2024-01-02`, period `2024-01-02 to 2024-02-15`, x `Observation date`, y `Rebased price (base date = 100)`, both lines start at 100. Matrix: `Correlation of daily returns`, `Selected dates: 2024-07-01 to 2025-07-01`, axes `Instrument`, scale -1 / 0 / 1 titled `Correlation (no unit)`. Rolling: `Rolling correlation, 30 paired returns`, `Brent and S&P 500, 2025-01-02 to 2025-06-24`, x `Date of the last return in the window`, y `Correlation (no unit)`. Colors: Brent #0072B2, WTI #009E73, S&P 500 #D55E00, NASDAQ #CC79A7, VIX #3A3F45 on Market Overview names, Price Comparison names and chart lines, with two and with four instruments. |
| Cause and investment advice | Pass | `Correlation does not show that oil causes market moves.` and `Nothing here is investment advice.` on both analysis pages: at the start, with results, with `cmp_message` or `corr_message`, with TC-07, and with `db_error`. |
| Loading and NFR-001 | Pass | With a 2 s stand-in delay, `Loading market data...` appears on all three pages. Market Overview, from `get` until the five statuses show and no spinner: real data first load 1.87 s, then 0.84 / 0.86 / 0.89 s (min, median, max of 5 new browsers); test data first load 1.89 s, then 0.84 / 0.86 / 0.98 s. |
| No SQL, formula or provider call in `app/` | Pass | Search of `app/` for SQL words, `psycopg`, `fred`, `eia`, `requests`, `http`, `pct_change`, `corr(`, `rolling(`, `std(`, `mean(`, `* 100`, `/ 100`, `diff(`: no match except `values.shift` in `charts.py`, which only finds isolated points to draw as markers. Imports from `analytics` are `service` and `models` only. |

**Real data (oil_stock, 2026-12-21):** all five instruments `Current`; for example Brent `83.33 USD per barrel`, `-0.95 (-1.13%)`, observation date `2026-12-15`, collection time `2026-12-20 23:51 UTC`. Five instruments from 2024-01-02 to 2025-06-30 compare without error (`Unmatched dates: 21.`, Brent and S&P 500 `0.18`, 365 paired returns). Correlation Analysis opens on 2025-12-21 to 2026-12-21 with all 25 matrix cells filled and `Windows: 213`.

**Narrow window (390 px):** on all three pages and on a comparison result, no element is wider than the viewport (`scrollWidth` 390).

**Screenshots** (temporary folder outside the repository; QA later copied them to `docs/testing/screenshots/`). TC-06 `tc06_one_instrument.png`; TC-07 `tc07_price_comparison.png`, `tc07_correlation.png`; TC-08 `tc08_missing_date.png`, `tc08_reversed_dates.png`, `tc08_no_shared_data.png`, `tc08_corr_reversed.png`; TC-09 `tc09_overview_outdated_1366.png`; TC-10 `tc10_overview.png`, `tc10_price_comparison.png`, `tc10_correlation.png`. Also the stand-in texts, the loading indicator, real data and the 390 px views.

```
> .venv/Scripts/python -m pytest tests/unit -q -p no:cacheprovider
160 passed in 9.08s
```

**Not run in this check:** the Selenium test suite in `tests/ui` and `tests/e2e` (QA's). Unit tests for `app/formatting.py` still do not exist.

---

**2026-12-21, first check. Built and checked without PostgreSQL.**

**Added**
- `app/main.py` (start and navigation), `app/market_overview.py`, `app/price_comparison.py`, `app/correlation_analysis.py`
- `app/components.py`, `app/charts.py`, `app/formatting.py`, `app/theme.py`, `app/styles.css`, `app/logo.svg`, `app/__init__.py`
- `.streamlit/config.toml`: page colors, no usage statistics, and no error details in the browser

**How it was checked**
Docker was not running. The real `analytics/service.py` was used, with only its query function replaced by one that reads `db/test_data/market_prices.csv`. The replacement and the browser scripts are temporary and not in the repository. Headless Chrome ran the same 50 checks at 1366x768 and at 390x844, and all passed.

| Criterion | Result | Evidence |
|---|---|---|
| Start command and addresses | Checked | The contract command, with another port and headless, with no database: all three addresses open with the right `h1` |
| Keys of section 6 | Checked without the test database | Each key was found by the browser checks |
| Message texts | Checked without the test database | TC-06 to TC-10 texts are exact. `No data available` and `the returns do not vary` were checked with changed data. |
| Main flow | Checked without the test database | `0.60`, `Paired returns: 32`, `+296.76%`, `-56.61%` |
| Window 30 to 60 | Checked without the test database | `Windows: 91. Latest value: 0.80.` becomes `Windows: 61. Latest value: 0.22.` |
| Matrix hover | Checked | Names, value and details line, also for `n/a`, and when all 25 cells are `n/a` |
| Chart titles, axes, period, colors | Checked | Screenshots |
| Cause and investment advice | Checked | Both analysis pages, in every state |
| Loading and NFR-001 | Loading checked. **Time with PostgreSQL not measured.** | Loading text seen on all pages with a 2-second delay. Market Overview took 0.73 s just after the app started, then 0.48 to 0.55 s in a new browser, without a database. |
| No SQL, formula or provider call in `app/` | Checked | Search of `app/` |

With `DB_PORT=5999` and the unchanged service, all three pages show the `db_error` text. The page source has no `5999`, `oil_app`, `psycopg` or `Traceback`.

```
> .venv/Scripts/python -m pytest tests/unit -q
160 passed in 9.12s
```

**For the browser tests**
- Streamlit adds a widget's container before its `input` or `[role="spinbutton"]`. Wait for the inner element.
- Chart titles are page text above the figure, inside the chart's container, not Plotly titles.
- The matrix has two heatmap layers. The lower one carries the hover text. The details line is split over two lines there.
- In a narrow window the sidebar starts closed, so its links have no visible text.
- Keys that start with `ui_` are for styling only. Do not use them in tests.

**Not run**
- Anything against PostgreSQL, real prices, or the full dataset.
- There are no unit tests for `app/formatting.py`.

**Known limits**
- The database error takes about 2 to 4 seconds to appear on Windows, because a refused connection is slow there.
- An invalid `APP_TODAY` shows Streamlit's general error text, without details.
- If the returns do not vary in any window, the rolling chart is empty and its latest value is `n/a`, as the contract describes.

## QA verification
*(QA Engineer.)*

Checked independently on 2026-12-21, about 00:30 to 00:40 UTC. Database: PostgreSQL 17.12 on `127.0.0.1:5434`.

**How it was checked**
- Each app was started with the contract command plus `--server.headless true`, with settings for that process only:
  - port 8501, `DB_NAME=oil_stock_test`, `APP_TODAY=2025-07-01`
  - port 8504, the same, plus a stand-in for the two texts that the test data cannot produce. A `sitecustomize.py` outside the repository wraps the real service, which still reads PostgreSQL. It changes VIX to `no_data` and Brent/S&P 500 to `no_variation`, and waits 2 s before each call.
- `check_t008.py` (outside the repository) drove headless Chrome 159 at 1366 x 1000, using the helpers in `tests/pages.py` read-only.
- Results: **main app 75 passed, 0 failed; stand-in 7 passed, 0 failed.** A first run had 1 failure in my own script: after reading a hover text it moved the mouse 400 px below the bottom matrix row, outside the window. With that fixed, the whole check was run again and gave 75 of 75.
- Expected values come from `CONTRACTS.md` section 6, `TEST_CASES.md` and my own recalculation of the data file (T-004 QA).
- Every app and browser was stopped afterwards.

**Screenshots** (copied from the frontend developer's temporary folder, names kept; I looked at each one):

| Case | Files in `docs/testing/screenshots/` |
|---|---|
| TC-06 | `tc06_one_instrument.png` |
| TC-07 | `tc07_price_comparison.png`, `tc07_correlation.png` |
| TC-08 | `tc08_missing_date.png`, `tc08_reversed_dates.png`, `tc08_no_shared_data.png`, `tc08_corr_reversed.png` |
| TC-09 | `tc09_overview_outdated_1366.png` |
| TC-10 | `tc10_overview.png`, `tc10_price_comparison.png`, `tc10_correlation.png` |
| Stand-in texts | `standin_no_data_overview.png`, `standin_no_variation_comparison.png`, `standin_no_variation_correlation.png` |
| Loading indicator | `loading_overview.png` |
| Main flow, charts, window message | `test_comparison_main_1366.png`, `test_correlation_default_1366.png`, `test_correlation_window_message.png` |

Not copied:
- `test_overview_1366.png`: the same view as the TC-09 file
- `real_overview.png`, `real_comparison.png`, `real_correlation.png`: the same views as the `real-data-*.png` files already there from T-010
- the four 390 px views: the narrow layout is not an acceptance criterion

| Criterion | Result | Command and evidence |
|---|---|---|
| Starts with the contract command; each page at its own address with the right heading | Pass | `python -m streamlit run app/main.py --server.address 127.0.0.1 --server.port 8501 --server.headless true`; `/_stcore/health` gave `ok`. `/` h1 `Market Overview`, `/price_comparison` h1 `Price Comparison`, `/correlation_analysis` h1 `Correlation Analysis`. On each page the sidebar links are exactly `Market Overview`, `Price Comparison`, `Correlation Analysis`. |
| Every widget and container key of section 6 exists on its page, in the browser against the test database | Pass | All 25 `overview_{SYMBOL}_*` keys, each with its exact text (for example `overview_WTI_status` `Outdated: 21 days old, limit 12 days`, `overview_VIX_collected_at` `2025-07-01 06:00 UTC`). `cmp_instruments`, `cmp_start_date` and `cmp_end_date`, with both dates starting at `yyyy-mm-dd`, and `cmp_compare`. After Compare: `cmp_chart`, `cmp_summary`, `cmp_change_BRENT/SP500`, `cmp_pair_BRENT_SP500_coefficient`, `_details`; and `_message` and `cmp_message` in their cases. With four instruments: all 6 `cmp_pair_*_details` in standard order and 4 `cmp_change_*`, and no key in reversed order. Correlation Analysis starts at Brent, S&P 500, 2024-07-01, 2025-07-01, `30`, and shows `corr_matrix`, `corr_pair_coefficient`, `corr_pair_details`, `corr_rolling_chart`, `corr_rolling_summary`; `corr_pair_message`, `corr_rolling_message` and `corr_message` appear in their cases. `db_error`: TC-10 in the full run (`TEST_EXECUTION_REPORT.md`, section 11) and the TC-10 screenshots. |
| Each message has its exact text; screenshots of TC-06 to TC-10; `No data available` and "the returns do not vary" through a stand-in | Pass | Exact in the browser: `Select at least two instruments to compare.` (with no results); `Insufficient data for Brent and S&P 500: 29 paired returns, at least 30 needed.` on both pages, with no coefficient; `Not enough shared data for this selection. Choose other dates or instruments.`; `The start date must be on or before the end date.` on both pages; `Insufficient data for this window: 32 paired returns, at least 60 needed.`; `Select two different instruments.` (with no results). The stand-in gave `No data available` for VIX, with no price, change, dates or collection time, and `Insufficient data for Brent and S&P 500: the returns do not vary.` on both pages. TC-10 `Market data is temporarily unavailable. Please try again later.` is checked by `test_tc10_database_unavailable` in the final full run, which passed. Screenshots: see the table above. |
| Main flow on the test database shows `0.60` and `Paired returns: 32` for Brent and S&P 500, 2024-01-02 to 2024-02-15 | Pass | `cmp_pair_BRENT_SP500_coefficient` `0.60`; details `Period: 2024-01-02 to 2024-02-15. Paired returns: 32. Excluded pairs: 0. Unmatched dates: 0.`; summary `Base date: 2024-01-02. Last shared date: 2024-02-15. Unmatched dates: 0.`; `+296.76%`, `-56.61%`. Expected values: METRICS section 5 Example B and TC-03. |
| Changing `corr_window` from 30 to 60 changes the rolling chart and `corr_rolling_summary` | Pass | `Window: 30 paired returns. Windows: 91. Latest value: 0.80.` became `Window: 60 paired returns. Windows: 61. Latest value: 0.22.`. The chart line went from 91 to 61 points, its first date from 2025-02-13 to 2025-03-28 and its last value from 0.799 to 0.219. The title became `Rolling correlation, 60 paired returns`. |
| Pointing at a matrix cell shows both names, the value and the pair's details, also for `n/a` | Pass | Real mouse movement (`ActionChains.move_to_element`) over the cell, reading Plotly's hover text. Brent x S&P 500: `Brent and S&P 500`, `-0.27`, `Period: 2025-01-02 to 2025-06-24. Paired returns: 120. Excluded pairs: 0. Unmatched dates: 7.` VIX x NASDAQ: `NASDAQ Composite and VIX`, `-0.72`, `Period: 2025-01-02 to 2025-06-30. Paired returns: 125. ...`; my recalculation from the data file gives -0.72 with n 125. `n/a` cell Brent x WTI on 2024-01-02 to 2024-02-15: `Brent and WTI`, `n/a`, `Period: none. Paired returns: 0. Excluded pairs: 0. Unmatched dates: 33.` Stand-in `no_variation` cell: `n/a` with its details line. |
| Every chart has a title, axis labels with units and its period; the rebased chart says base date = 100; one color per instrument | Pass | Rebased chart: title `Prices rebased to 100 on 2024-01-02`, period `2024-01-02 to 2024-02-15`, x `Observation date`, y `Rebased price (base date = 100)`; both lines start at 100 on 2024-01-02 and end at 396.76 and 43.39. Matrix: `Correlation of daily returns`, `Selected dates: 2024-07-01 to 2025-07-01`, axes `Instrument`, color scale `Correlation (no unit)`. Rolling chart: `Rolling correlation, 30 paired returns`, `Brent and S&P 500, 2025-01-02 to 2025-06-24`, x `Date of the last return in the window`, y `Correlation (no unit)`. Colors: Brent `#0072B2`, WTI `#009E73`, S&P 500 `#D55E00`, NASDAQ Composite `#CC79A7`, VIX `#3A3F45`, the same on the Market Overview names, the Price Comparison names and the chart lines with two and with four instruments. |
| Both analysis pages say that correlation does not prove cause and that nothing here is investment advice | Pass | `Correlation does not show that oil causes market moves.` and `Nothing here is investment advice.` were found on Price Comparison at the start, with `cmp_message`, with results and with TC-07, and on Correlation Analysis with results, with TC-07 and with `corr_message`. With `db_error`: screenshots `tc10_price_comparison.png` and `tc10_correlation.png`. |
| A loading indicator appears while data is fetched; Market Overview loads within 3 s (NFR-001), time recorded | Pass | Stand-in with a 2 s delay: `Loading market data...` seen on all three pages (see `loading_overview.png`). Timing (`time_overview.py`, nothing else running, 6 loads, each in a new headless Chrome, from `get` until 5 statuses have text, no spinner and the script is idle). Test data: 1.580, 0.543, 0.570, 0.570, 0.530, 0.620 s. Real data (`oil_stock`, no `APP_TODAY`): 1.635, 0.529, 0.560, 0.565, 0.569, 0.563 s. The slowest is the first load after the app starts, 1.64 s, against a limit of 3 s. |
| `app/` has no SQL, no metric formula and no call to FRED or EIA | Pass | `grep -rniE` over `app/` for SQL statements on `mart`, `raw`, `meta` or `fact_`, `psycopg`, `sqlalchemy`, `fred`, `eia`, `requests`, `urllib`, `http(s)://` and `api_key`: the only hit is the SVG namespace in `app/logo.svg`. Searching for formula patterns (`pct_change`, `.corr(`, `corrcoef`, `rolling(`, `.std(`, `.mean(`, `* 100`, `/ 100`, `.diff(`, `.shift(`, `numpy`, `sqrt`) found only `values.shift` in `app/charts.py:113`, which marks isolated points, and the function name `_show_rolling`. `app/` imports only `analytics.service` and `analytics.models`. |

**Not checked by QA:** the 390 px layout (not a criterion) and browsers other than Chrome. There are still no unit tests for `app/formatting.py`. That is not a criterion of this task, but the formats are checked through the browser.

**Verdict:** pass

## Review
*(Project Manager.)* Reviewed on 2026-12-21.

**Verdict: done.**

**What I read:** this file, the module sizes of `app/` (21 to 171 lines each), the imports of every package in the project, and seven of the screenshots in `docs/testing/screenshots/`: `test_comparison_main_1366.png`, `tc07_price_comparison.png`, `tc10_overview.png`, `standin_no_data_overview.png`, `loading_overview.png`, `t009-failure-screenshot-demo.png` and, in the T-010 review, `real-data-market-overview.png`. Each shows what the QA table says it shows. The folder holds 22 PNG files. The implementer's check (117 + 29 + 11 + 1 browser checks) and QA's check (75 + 7) were made with separate scripts and agree.

| Criterion | Evidence | Accepted |
|---|---|---|
| 1. Contract start command, three addresses, right headings | QA: contract command, health `ok`, three `h1` and three sidebar links | yes |
| 2. Every key of section 6, in the browser, on the test database | QA listed every key, with exact texts. I checked that every key the tests use matches a key or key pattern in `CONTRACTS.md` section 6; none is missing. | yes |
| 3. Exact messages; screenshots of TC-06 to TC-10; the two stand-in texts | QA: every message exact. The screenshots were first in a temporary folder named in the handoff; QA copied them, with the stand-in and loading views, into `docs/testing/screenshots/` and listed them per case. That meets the intent: the evidence is now kept with the project. The stand-in wrapped the real service, which still read PostgreSQL, and changed only its result. | yes |
| 4. Main flow shows `0.60` and `Paired returns: 32` | QA and screenshot `test_comparison_main_1366.png`: `0.60`, the details line, `+296.76%`, `-56.61%` | yes |
| 5. Window 30 to 60 changes chart and summary | QA: 91 to 61 windows, latest 0.80 to 0.22, title changes | yes |
| 6. Matrix hover, also for `n/a` | QA with real mouse movement: names, value and details for three cells, an `n/a` cell and a stand-in `no_variation` cell. QA's own recalculation of NASDAQ x VIX (-0.72, n 125) agrees. | yes |
| 7. Titles, axes with units, period, base date = 100, one color per instrument | QA listed all three charts and the five colors on every page; visible in the screenshots | yes |
| 8. Cause and investment-advice notes on both analysis pages | QA in every state, including with `db_error`; visible in the screenshots | yes |
| 9. Loading indicator; Market Overview within 3 s | `loading_overview.png`; QA timings 0.53 to 1.64 s on real and test data, the slowest being the first load after start | yes |
| 10. No SQL, formula or provider call in `app/` | QA search: only the SVG namespace and `values.shift` for chart markers. `app/` imports only `analytics.service` and `analytics.models` | yes |

**Contract drift:** none. The `ui_` keys are for styling only and are not part of the contract; the handoff tells the tests not to use them, and none does.

**Scope and stack:** in scope. Streamlit and Plotly only. Three pages; no monitoring page.

**Follow-ups (do not block this task)**
- **No unit tests for `app/formatting.py`.** Not a criterion; the formats are checked in the browser by TC-01 to TC-09. Logged under "Follow-ups after Stage 1" in the roadmap.
- **Narrow layout and other browsers** were checked once by the implementer (390 px) and not by QA. Neither is a criterion. The README (T-011) should name Chrome as the tested browser.
