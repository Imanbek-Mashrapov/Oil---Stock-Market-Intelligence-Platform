# Test Cases

The 15 test cases of Stage 1. The approach is in [TEST_STRATEGY.md](TEST_STRATEGY.md).

**Status:** every case passed in the full test run of 2026-12-21, and again in the final run that day (section 11 of the report). The results are in [TEST_EXECUTION_REPORT.md](TEST_EXECUTION_REPORT.md).

| ID | Title | Type | Status |
|---|---|---|---|
| [TC-01](#tc-01) | Market Overview opens and shows all five indicators | Selenium | Pass |
| [TC-02](#tc-02) | Each indicator shows its observation date and collection time | Selenium | Pass |
| [**TC-03**](#tc-03) | **Complete main flow, steps 1 to 16** | Selenium, end-to-end | Pass |
| [TC-04](#tc-04) | The displayed correlation and number of observations match the known values | Selenium | Pass |
| [TC-05](#tc-05) | Correlation Analysis shows the matrix, and changing the window updates the rolling chart | Selenium | Pass |
| [TC-06](#tc-06) | Only one instrument selected: the app asks for two | Selenium, negative | Pass |
| [TC-07](#tc-07) | Fewer than 30 paired returns: a warning appears instead of a number | Selenium, negative | Pass |
| [TC-08](#tc-08) | Incomplete or empty date range: a clear message, no crash | Selenium, negative | Pass |
| [TC-09](#tc-09) | Old data is marked as outdated | Selenium | Pass |
| [TC-10](#tc-10) | Database unavailable: a clear message without technical details | Selenium, negative | Pass |
| [TC-11](#tc-11) | Returns and correlation match worked examples | Unit | Pass |
| [TC-12](#tc-12) | A negative oil price produces no return and is counted as excluded | Unit | Pass |
| [TC-13](#tc-13) | The service returns the right rows from PostgreSQL, aligned by date | Integration | Pass |
| [TC-14](#tc-14) | Loading the same data twice creates no duplicates | Integration | Pass |
| [TC-15](#tc-15) | Missing FRED values and API errors are handled | Unit | Pass |

## Before you start

Do this once, in PowerShell, from the project folder. You need Docker, Python 3.11, Chrome and a `.env` file with the database passwords. If you use a virtual environment, activate it in every new window.

```powershell
python -m pip install -r requirements-dev.txt
docker compose up -d --wait db
python -m db.setup
```

**Setup T: test data and app.** The preconditions below refer to this.

```powershell
python -m db.seed_test_data
$env:DB_NAME = "oil_stock_test"
$env:APP_TODAY = "2025-07-01"
python -m streamlit run app/main.py --server.address 127.0.0.1 --server.port 8502 --server.headless true
```

The app is then at http://127.0.0.1:8502. Leave this window open while you test. Close it when you finish, so that these settings do not stay active.

**How to run a case**
- **Selenium cases (TC-01 to TC-10):** follow the steps in Chrome. The automated versions start the app themselves, so close the app from Setup T before you run them.
- **Unit and integration cases (TC-11 to TC-15):** run the command in the case. The steps say what the test does. The case passes if the result shows at least one `passed` and no `failed` or `error`.

**How to read a case**
- `Text like this` in an expected result must match the page exactly.
- **Part A** and **Part B** are the two parts of the test data, described in [TEST_STRATEGY.md](TEST_STRATEGY.md#4-test-data).
- A name in brackets, such as (`cmp_message`), is the key that Selenium uses to find the element. You do not need it when testing by hand.
- A case passes only if every step gives its expected result.

---

<a id="tc-01"></a>
## TC-01: Market Overview opens and shows all five indicators

| | |
|---|---|
| **Type** | Selenium |
| **Requirements** | FR-024, FR-025 |
| **Preconditions** | Setup T |
| **Test data** | Part B, the two latest prices of each instrument in `db/test_data/market_prices.csv` |
| **Status** | Pass, 2026-12-21 |

| Step | Action | Expected result |
|---|---|---|
| 1 | Open http://127.0.0.1:8502 | The heading is `Market Overview` |
| 2 | Look at the sidebar | It has three links: `Market Overview`, `Price Comparison`, `Correlation Analysis` |
| 3 | Look at the indicators | Exactly five are shown: Brent, WTI, S&P 500, NASDAQ Composite, VIX |
| 4 | Read the five prices (`overview_{SYMBOL}_price`) | The price in the table below |
| 5 | Read the five changes (`overview_{SYMBOL}_change`) | The change in the table below |

| Instrument | Previous price in the file | Price | Change |
|---|---|---|---|
| Brent | 69.84 | `72.08 USD per barrel` | `+2.24 (+3.21%)` |
| WTI | 69.76 | `68.66 USD per barrel` | `-1.10 (-1.58%)` |
| S&P 500 | 3,815.00 | `3,750.59 index points` | `-64.41 (-1.69%)` |
| NASDAQ Composite | 11,657.73 | `11,494.70 index points` | `-163.03 (-1.40%)` |
| VIX | 39.83 | `42.43 index points` | `+2.60 (+6.53%)` |

<a id="tc-02"></a>
## TC-02: Each indicator shows its observation date and collection time

| | |
|---|---|
| **Type** | Selenium |
| **Requirements** | FR-026 |
| **Preconditions** | Setup T |
| **Test data** | Part B, last dates |
| **Status** | Pass, 2026-12-21 |

| Step | Action | Expected result |
|---|---|---|
| 1 | Open http://127.0.0.1:8502 | The heading is `Market Overview` |
| 2 | Read the observation date of Brent (`overview_BRENT_observation_date`) | `2025-06-24` |
| 3 | Read the observation date of WTI | `2025-06-10` |
| 4 | Read the observation dates of S&P 500, NASDAQ Composite and VIX | `2025-06-30` for all three |
| 5 | Read the collection time of all five (`overview_{SYMBOL}_collected_at`) | `2025-07-01 06:00 UTC` for all five |

<a id="tc-03"></a>
## TC-03: Complete main flow, steps 1 to 16

The step numbers are those of the sequence flow. A user cannot see steps 2 to 5 and 9 to 15 happen, so this case checks what they leave on the page. TC-11 and TC-13 test the calculation and the database reads directly.

| | |
|---|---|
| **Type** | Selenium, end-to-end |
| **Requirements** | UC-001, UC-002, FR-028, FR-029, FR-030 |
| **Preconditions** | Setup T. Use one browser window for the whole case, and do not reload the page. |
| **Test data** | Brent and S&P 500, 2024-01-02 to 2024-02-15 (Part A) |
| **Status** | Pass, 2026-12-21 |

| Step | Action | Expected result |
|---|---|---|
| 1 | **User opens the dashboard.** Open http://127.0.0.1:8502 | The heading is `Market Overview` |
| 2 | **App requests the market overview.** Wait for the page to load | No error message is shown (`db_error` is absent) |
| 3 | **Service fetches the latest prices of five indicators.** Count the indicators | Brent, WTI, S&P 500, NASDAQ Composite and VIX are present |
| 4 | **Database returns observations.** Read the observation date of Brent | `2025-06-24` |
| 5 | **Service returns the latest prices.** Read the five prices | Each has a number. None shows `No data available`. |
| 6 | **App displays Market Overview.** Look at the whole page | Each of the five indicators has a price, a change, an observation date, a collection time and a status |
| 7 | **User selects Brent and S&P 500.** Click `Price Comparison` in the sidebar, then choose both in the instrument list (`cmp_instruments`) | The heading is `Price Comparison`. The list shows `Brent` and `S&P 500`. No result is shown yet. |
| 8 | **User selects the dates and presses Compare.** Enter start 2024-01-02 and end 2024-02-15, then press `Compare` | Both dates stay in their fields |
| 9 | **App requests the comparison.** Wait for the result | Neither `cmp_message` nor `db_error` is shown |
| 10 | **Service fetches aligned observations.** Read the summary (`cmp_summary`) | `Base date: 2024-01-02. Last shared date: 2024-02-15. Unmatched dates: 0.` |
| 11 | **Database returns data.** Read the details line (`cmp_pair_BRENT_SP500_details`) | `Period: 2024-01-02 to 2024-02-15. Paired returns: 32. Excluded pairs: 0. Unmatched dates: 0.` |
| 12 | **Service calculates returns and correlation.** Read the coefficient (`cmp_pair_BRENT_SP500_coefficient`) | `0.60` |
| 13 | **Service returns the analytics.** Read the change of each instrument (`cmp_change_BRENT`, `cmp_change_SP500`) | Brent `+296.76%`, S&P 500 `-56.61%` |
| 14 | **App builds the chart.** Look at the chart area (`cmp_chart`) | A line chart is drawn |
| 15 | **Plotly returns the figure.** Look at the lines | There are two lines, Brent and S&P 500. Both are at 100 on 2024-01-02. On 2024-02-15, Brent is near 397 and S&P 500 near 43. |
| 16 | **App displays the comparison and results.** Look at the whole page | The heading is still `Price Comparison`. The chart, summary, both changes, coefficient and details line are all on the page. |

**Where the changes come from:** the four returns in `METRICS.md`, section 5, Example A repeat eight times. Brent: (1.10 × 0.90 × 1.20 × 1.00)^8 = 3.9676, which is +296.76%. S&P 500: (1.30 × 0.90 × 1.10 × 0.70)^8 = 0.4339, which is -56.61%.

<a id="tc-04"></a>
## TC-04: The displayed correlation and number of observations match the known values

| | |
|---|---|
| **Type** | Selenium |
| **Requirements** | FR-031, FR-034 |
| **Preconditions** | Setup T |
| **Test data** | Brent and S&P 500, 2024-01-02 to 2024-02-15 (Part A). Expected: coefficient `0.60`, 32 paired returns. |
| **Status** | Pass, 2026-12-21 |

**Where the expected values come from:** `METRICS.md`, section 5, Example B. Four pairs of returns repeat eight times, which makes 33 prices and 32 paired returns. The sum of the products is 4,800 and the sums of squares are 4,000 and 16,000, so the correlation is 4,800 / √(4,000 × 16,000) = 4,800 / 8,000 = **0.60**. This was worked out by hand, not read from the app.

| Step | Action | Expected result |
|---|---|---|
| 1 | Open http://127.0.0.1:8502/price_comparison. Select Brent and S&P 500, start 2024-01-02, end 2024-02-15. Press `Compare`. | A result appears, and no message (`cmp_message`) |
| 2 | Read the coefficient (`cmp_pair_BRENT_SP500_coefficient`) | `0.60` |
| 3 | Read the details line (`cmp_pair_BRENT_SP500_details`) | `Period: 2024-01-02 to 2024-02-15. Paired returns: 32. Excluded pairs: 0. Unmatched dates: 0.` |
| 4 | Click `Correlation Analysis` in the sidebar | The heading is `Correlation Analysis`. The instruments are already Brent and S&P 500. |
| 5 | Set the start to 2024-01-02, then the end to 2024-02-15 | The result updates without a button |
| 6 | Read the coefficient (`corr_pair_coefficient`) | `0.60` |
| 7 | Read the details line (`corr_pair_details`) | The same text as in step 3 |

<a id="tc-05"></a>
## TC-05: Correlation Analysis shows the matrix, and changing the window updates the rolling chart

| | |
|---|---|
| **Type** | Selenium |
| **Requirements** | FR-032, FR-033, UC-003 |
| **Preconditions** | Setup T |
| **Test data** | Part B with the start values of the page (2024-07-01 to 2025-07-01), then Part A |
| **Status** | Pass, 2026-12-21 |

| Step | Action | Expected result |
|---|---|---|
| 1 | Open http://127.0.0.1:8502/correlation_analysis | The heading is `Correlation Analysis`. Brent, S&P 500, 2024-07-01, 2025-07-01 and window 30 are already selected. |
| 2 | Look at the matrix (`corr_matrix`) | The 25 values in the table below |
| 3 | Read the coefficient (`corr_pair_coefficient`) and the details line (`corr_pair_details`) | `-0.27` and `Period: 2025-01-02 to 2025-06-24. Paired returns: 120. Excluded pairs: 0. Unmatched dates: 7.` |
| 4 | Read the rolling summary (`corr_rolling_summary`) | `Window: 30 paired returns. Windows: 91. Latest value: 0.80.` |
| 5 | Choose window 60 | The line changes. The summary is `Window: 60 paired returns. Windows: 61. Latest value: 0.22.` |
| 6 | Choose window 90 | The line changes. The summary is `Window: 90 paired returns. Windows: 31. Latest value: -0.12.` |
| 7 | Choose window 30 again. Set the start to 2024-01-02, then the end to 2024-02-15. | The summary is `Window: 30 paired returns. Windows: 3. Latest value: 0.60.` |
| 8 | Look at the matrix again | Brent and S&P 500 show `0.60` with each other (2 cells) and `1.00` with themselves (2 cells). The other 21 cells show `n/a`. |
| 9 | Choose window 60 | No rolling chart is shown. The message (`corr_rolling_message`) is `Insufficient data for this window: 32 paired returns, at least 60 needed.` |

Matrix in step 2:

| | Brent | WTI | S&P 500 | NASDAQ Composite | VIX |
|---|---|---|---|---|---|
| **Brent** | `1.00` | `0.93` | `-0.27` | `-0.28` | `0.27` |
| **WTI** | `0.93` | `1.00` | `-0.37` | `-0.37` | `0.29` |
| **S&P 500** | `-0.27` | `-0.37` | `1.00` | `0.94` | `-0.71` |
| **NASDAQ Composite** | `-0.28` | `-0.37` | `0.94` | `1.00` | `-0.72` |
| **VIX** | `0.27` | `0.29` | `-0.71` | `-0.72` | `1.00` |

**Where the expected values come from:** steps 2 to 6 were calculated from the test data file with a separate script that does not use the app's code. Step 7 is `METRICS.md`, section 7, Example B.

<a id="tc-06"></a>
## TC-06: Only one instrument selected: the app asks for two

| | |
|---|---|
| **Type** | Selenium, negative |
| **Requirements** | TRD 9.4 |
| **Preconditions** | Setup T |
| **Test data** | Brent only, 2024-01-02 to 2024-02-15 |
| **Status** | Pass, 2026-12-21 |

| Step | Action | Expected result |
|---|---|---|
| 1 | Open http://127.0.0.1:8502/price_comparison | The heading is `Price Comparison`. No instrument is selected, and both dates show `yyyy-mm-dd`. |
| 2 | Select Brent only. Enter start 2024-01-02 and end 2024-02-15. Press `Compare`. | The message (`cmp_message`) is `Select at least two instruments to compare.` |
| 3 | Look for results | No chart, coefficient or summary is shown |
| 4 | Add S&P 500 and press `Compare` | The message is gone, and the coefficient is `0.60` |

<a id="tc-07"></a>
## TC-07: Fewer than 30 paired returns: a warning appears instead of a number

| | |
|---|---|
| **Type** | Selenium, negative |
| **Requirements** | UC-002, UC-003 (alternative flows) |
| **Preconditions** | Setup T |
| **Test data** | Brent and S&P 500 from 2024-01-02. Ending on 2024-02-12 gives 30 prices and 29 returns. Ending on 2024-02-13 gives 31 prices and 30 returns. |
| **Status** | Pass, 2026-12-21 |

| Step | Action | Expected result |
|---|---|---|
| 1 | Open http://127.0.0.1:8502/price_comparison. Select Brent and S&P 500, start 2024-01-02, end 2024-02-12. Press `Compare`. | The warning (`cmp_pair_BRENT_SP500_message`) is `Insufficient data for Brent and S&P 500: 29 paired returns, at least 30 needed.` |
| 2 | Look for a coefficient (`cmp_pair_BRENT_SP500_coefficient`) | None is shown, not even `0.00` |
| 3 | Look at the chart | It is still shown, because a chart needs only 2 shared dates |
| 4 | Change the end to 2024-02-13 and press `Compare` | The warning is gone. The coefficient is `0.60`, and the details line is `Period: 2024-01-02 to 2024-02-13. Paired returns: 30. Excluded pairs: 0. Unmatched dates: 0.` |
| 5 | Click `Correlation Analysis` in the sidebar. Set the start to 2024-01-02, then the end to 2024-02-12. | The warning (`corr_pair_message`) has the same text as in step 1, and no coefficient is shown |
| 6 | Look at the rolling part | No rolling chart is shown. The message (`corr_rolling_message`) is `Insufficient data for this window: 29 paired returns, at least 30 needed.` |

<a id="tc-08"></a>
## TC-08: Incomplete or empty date range: a clear message, no crash

| | |
|---|---|
| **Type** | Selenium, negative |
| **Requirements** | FR-029, TRD 9.4 |
| **Preconditions** | Setup T |
| **Test data** | Brent and S&P 500. The range 2024-02-16 to 2025-01-01 has no prices. |
| **Status** | Pass, 2026-12-21 |

After each of steps 1 to 4, also check that the heading `Price Comparison` is still there, that only one message and no result is shown, and that no program error is on the page.

| Step | Action | Expected result |
|---|---|---|
| 1 | Open http://127.0.0.1:8502/price_comparison. Select Brent and S&P 500, leave both dates empty, and press `Compare`. | The message (`cmp_message`) is `Select both a start date and an end date.` |
| 2 | Enter start 2024-02-15 only, and press `Compare` | `Select both a start date and an end date.` |
| 3 | Enter end 2024-01-02, which is before the start, and press `Compare` | `The start date must be on or before the end date.` |
| 4 | Change to start 2024-02-16 and end 2025-01-01, and press `Compare` | `Not enough shared data for this selection. Choose other dates or instruments.` |
| 5 | Click `Correlation Analysis` in the sidebar, and set the end to 2024-06-28, which is before the start of 2024-07-01 | The message (`corr_message`) is `The start date must be on or before the end date.` No matrix, coefficient or rolling chart is shown. |

<a id="tc-09"></a>
## TC-09: Old data is marked as outdated

| | |
|---|---|
| **Type** | Selenium |
| **Requirements** | FR-037 |
| **Preconditions** | Setup T. Its fixed date, 2025-07-01, matters here. |
| **Test data** | Age on 2025-07-01: WTI 21 days, Brent 7 days, the other three 1 day. Limits: 12 days for oil, 5 days for the others. |
| **Status** | Pass, 2026-12-21 |

| Step | Action | Expected result |
|---|---|---|
| 1 | Open http://127.0.0.1:8502 and read the status of WTI (`overview_WTI_status`) | `Outdated: 21 days old, limit 12 days` |
| 2 | Look at the price and date of WTI | Both are still shown. The date is `2025-06-10`. |
| 3 | Read the status of Brent | `Current`. Its 7 days would be too old for a stock index, but not for oil. |
| 4 | Read the status of S&P 500, NASDAQ Composite and VIX | `Current` for all three |

<a id="tc-10"></a>
## TC-10: Database unavailable: a clear message without technical details

| | |
|---|---|
| **Type** | Selenium, negative |
| **Requirements** | NFR-014 |
| **Preconditions** | A second copy of the app runs on port 8503 and looks for the database on port 5999, where nothing is listening. Start it in a new PowerShell window with the commands below. **Do not stop any database.** |
| **Test data** | None. The database cannot be reached. |
| **Status** | Pass, 2026-12-21 |

```powershell
Test-NetConnection 127.0.0.1 -Port 5999   # TcpTestSucceeded must be False
$env:DB_NAME = "oil_stock_test"
$env:APP_TODAY = "2025-07-01"
$env:DB_PORT = "5999"
python -m streamlit run app/main.py --server.address 127.0.0.1 --server.port 8503 --server.headless true
```

| Step | Action | Expected result |
|---|---|---|
| 1 | Open http://127.0.0.1:8503 and wait up to 15 seconds | The heading is `Market Overview`. The message (`db_error`) is `Market data is temporarily unavailable. Please try again later.` No prices are shown. |
| 2 | Click `Price Comparison` in the sidebar. Select Brent and S&P 500, start 2024-01-02, end 2024-02-15. Press `Compare`. | The heading is `Price Comparison`, the same message appears, and no result is shown |
| 3 | Click `Correlation Analysis` in the sidebar | The heading is `Correlation Analysis`, the same message appears, and no result is shown |
| 4 | Repeat steps 1 to 3. On each page, once the message is shown, search the page (Ctrl+F) for `5999`, `127.0.0.1`, `oil_app`, `psycopg` and `Traceback`. | None is found on any page |

<a id="tc-11"></a>
## TC-11: Returns and correlation match worked examples

| | |
|---|---|
| **Type** | Unit |
| **Requirements** | FR-018, FR-031 |
| **Preconditions** | Python packages installed. No database or app is needed. |
| **Test data** | `METRICS.md`, section 2, Example A, and section 5, Examples A and B |
| **Run** | `python -m pytest tests/unit -k tc11 -v` |
| **Status** | Pass, 2026-12-21 |

| Step | Action | Expected result |
|---|---|---|
| 1 | Calculate `daily_returns` for the prices 80.00, 82.00, 77.90 | No value, +2.5, -5.0 (percent) |
| 2 | Calculate `correlate` for the 33 prices of section 5, Example B | Coefficient 0.60, 32 paired returns, 0 excluded pairs, 0 unmatched dates |
| 3 | Calculate `correlate` for the 6 Brent and 5 S&P 500 prices of section 5, Example A | No coefficient, reason `too_few_pairs`, 4 paired returns, 1 unmatched date, period 2024-01-10 to 2024-01-17 |
| 4 | Calculate `rolling_correlation` for the same prices with a window of 4, which shows the number that step 3 withholds | One value, 0.60, on 2024-01-17. A result of 0.67 means that returns were calculated before the dates were aligned. |

Calculated numbers may differ from the expected ones by at most 0.000001, because computer arithmetic is not exact.

<a id="tc-12"></a>
## TC-12: A negative oil price produces no return and is counted as excluded

| | |
|---|---|
| **Type** | Unit |
| **Requirements** | D-04 (negative prices), which adds a rule to FR-018 |
| **Preconditions** | Python packages installed. No database or app is needed. |
| **Test data** | `METRICS.md`, section 5, Example C: WTI 18.00, -36.98, 9.00, 13.50 and S&P 500 2,800, 2,750, 2,700, 2,754, on 2020-04-17, 2020-04-20, 2020-04-21 and 2020-04-22 |
| **Run** | `python -m pytest tests/unit -k tc12 -v` |
| **Status** | Pass, 2026-12-21 |

| Step | Action | Expected result |
|---|---|---|
| 1 | Calculate `daily_returns` for WTI | No value on 2020-04-17, 2020-04-20 and 2020-04-21. +50.0 on 2020-04-22. |
| 2 | Look at 2020-04-21 again | It is not -124.34 (the formula without the rule) and not -50.0 (the negative price deleted first) |
| 3 | Calculate `correlate` for WTI and S&P 500 | 2 excluded pairs, 1 paired return, 0 unmatched dates, period 2020-04-21 to 2020-04-22 |
| 4 | Look at the coefficient of step 3 | None, with the reason `too_few_pairs` |

<a id="tc-13"></a>
## TC-13: The service returns the right rows from PostgreSQL, aligned by date

| | |
|---|---|
| **Type** | Integration |
| **Requirements** | FR-015, FR-019 |
| **Preconditions** | Database running and test data loaded (`python -m db.seed_test_data`). The app is not needed. |
| **Test data** | Part A, and Part B from 2025-01-02 to 2025-07-01. In Part B, 2025-02-17 and 2025-05-26 have no S&P 500 price. 2025-05-05 and the four weekdays after 2025-06-24 have no Brent price. |
| **Run** | `python -m pytest tests/integration -k tc13 -v` |
| **Status** | Pass, 2026-12-21 |

| Step | Action | Expected result |
|---|---|---|
| 1 | Call `get_latest_prices` with today = 2025-07-01 | Five items, in the order BRENT, WTI, SP500, NASDAQ, VIX, with the dates 2025-06-24, 2025-06-10, 2025-06-30, 2025-06-30, 2025-06-30 and the prices of TC-01 |
| 2 | Call `compare_prices` for BRENT and SP500, 2024-01-02 to 2024-02-15 | 33 rows. The first is 2024-01-02 with 100.00 and 1,000.00. The last is 2024-02-15 with 396.76 and 433.92 (rounded to 2 decimals). Both end dates are included. |
| 3 | Look at the unmatched dates of step 2 | 0 |
| 4 | Call `compare_prices` for BRENT and SP500, 2025-01-02 to 2025-07-01 | 121 rows |
| 5 | Compare every row of step 4 with the test data file in `db/test_data/` | The dates and prices are the same. 2025-02-17 and 2025-05-05 are not among them. |
| 6 | Look at the unmatched dates of step 4 | 7 |

<a id="tc-14"></a>
## TC-14: Loading the same data twice creates no duplicates

| | |
|---|---|
| **Type** | Integration |
| **Requirements** | FR-010, NFR-005 |
| **Preconditions** | Database running and test data loaded (`python -m db.seed_test_data`). The connection uses the role `oil_loader` and the database `oil_stock_test`. |
| **Test data** | Three Brent prices in the gap, where the test data has none: 2024-06-03 80.00, 2024-06-04 82.00, 2024-06-05 77.90 |
| **Run** | `python -m pytest tests/integration -k tc14 -v` |
| **Status** | Pass, 2026-12-21 |

| Step | Action | Expected result |
|---|---|---|
| 1 | Count the rows in `raw.market_prices`. Call the number **N**. | N is more than 0 |
| 2 | Save the three prices with `save_observations`, and commit | 3 inserted, 0 updated. The table has N + 3 rows. |
| 3 | Save the same three prices again, with a later collection time, and commit | 0 inserted, 0 updated. The table still has N + 3 rows, and the three collection times have not changed. |
| 4 | Change 2024-06-05 to 78.00, save all three again, and commit | 0 inserted, 1 updated. The table still has N + 3 rows, and the price on 2024-06-05 is 78.00. |
| 5 | Search for a symbol, date and source that occur more than once | None |
| 6 | Run `python -m db.seed_test_data` | The table has N rows again |

<a id="tc-15"></a>
## TC-15: Missing FRED values and API errors are handled

| | |
|---|---|
| **Type** | Unit |
| **Requirements** | FR-005, FR-006 |
| **Preconditions** | Python packages installed. No internet, database or real API key is needed. The test uses the made-up key `test-key-123`. |
| **Test data** | Recorded or made-up provider responses, described in each step |
| **Run** | `python -m pytest tests/unit -k tc15 -v` |
| **Status** | Pass, 2026-12-21 |

| Step | Action | Expected result |
|---|---|---|
| 1 | FRED returns for SP500: 2025-01-02 `"4100.50"`, 2025-01-03 `"."`, 2025-01-06 `"4120.25"` | 2 observations, 4100.50 and 4120.25. There is none for 2025-01-03, and no price is 0. |
| 2 | EIA returns for BRENT: 2025-01-02 `"82.00"` as text, 2025-01-03 null | 1 observation, with the price as the number 82.00 |
| 3 | The provider answers 503 once, then sends valid data | The observations are returned after 2 requests |
| 4 | The provider always answers 429 (too many requests) | 4 requests: the first one and 3 retries. Then `ProviderError`. |
| 5 | The provider always answers 503, and then the same with a network error | Each time: 4 requests, then `ProviderError` |
| 6 | The provider answers 400 (bad request) | 1 request, with no retry. Then `ProviderError`. |
| 7 | Read the error messages and log lines of steps 3 to 6 | None contains `test-key-123` |
