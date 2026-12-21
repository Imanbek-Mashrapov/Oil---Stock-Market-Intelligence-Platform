# Contracts

Everything two parts of the project share in Stage 1. Follow it exactly. To change it, ask the Project Manager first.

**Based on:** `SEQUENCE_FLOW.md` (approved 2026-12-21), `METRICS.md` (all formulas and number formats) and `REQUIREMENTS_REVIEW.md`.

**Working defaults:** D-04, D-05, D-06, D-09, D-13, D-14, D-16, D-17 and D-18 are used here as working defaults. They were accepted together for Stage 1, not approved one by one.

| Section | Built by | Used by |
|---|---|---|
| 1. Instruments | Data Engineer, Financial Analyst | everyone |
| 2. Database | Data Engineer | Financial Analyst, QA Engineer |
| 3. Settings | Data Engineer | everyone |
| 4. Loader | Data Engineer | QA Engineer |
| 5. Analytics Service | Financial Analyst | Frontend Developer, QA Engineer |
| 6. Pages | Frontend Developer | QA Engineer |
| 7. Ports and commands | all | everyone |
| 8. **Proposed for Stage 2a (not in force)** | Project Manager, then T-302 | everyone |

Sections 1 to 7 stay in force until T-302 is done. Section 8 is a proposal: nobody builds against it until T-302 moves it into sections 1 to 7 and records each change in the Changes table.

## 1. Instruments

This order is the **standard order**. Use it for lists, table columns, and the two symbols in a pair (`BRENT_SP500`, never `SP500_BRENT`).

| Symbol | Display name | Currency | Unit | Provider (`source`) | Series ID | Outdated after |
|---|---|---|---|---|---|---|
| `BRENT` | Brent | `USD` | `barrel` | `EIA` | `RBRTE` | 12 days |
| `WTI` | WTI | `USD` | `barrel` | `EIA` | `RWTC` | 12 days |
| `SP500` | S&P 500 | null | `index_points` | `FRED` | `SP500` | 5 days |
| `NASDAQ` | NASDAQ Composite | null | `index_points` | `FRED` | `NASDAQCOM` | 5 days |
| `VIX` | VIX | null | `index_points` | `FRED` | `VIXCLS` | 5 days |

- Each symbol has exactly one provider (D-01). The age limits are D-06, a working default. A value exactly at the limit is still current.
- The loader holds the currency, unit, provider and series ID, and writes the first three to the database. `analytics/models.py` holds the display name and age limit. Nobody keeps a second copy.

## 2. Database

PostgreSQL 17. One server with two databases that have the same structure: `oil_stock` (real data) and `oil_stock_test` (fixed test data).

Schemas: `raw`, `mart` and `meta`. D-14 also names `staging`, which has nothing in it until Stage 2 and is created then.

### `raw.market_prices`

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | `BIGSERIAL` | no | Primary key |
| `symbol` | `VARCHAR(20)` | no | From section 1 |
| `observation_date` | `DATE` | no | The date the price is for |
| `price` | `NUMERIC(18,6)` | no | Can be zero or negative (D-04) |
| `currency` | `VARCHAR(3)` | **yes** | Null for indices (D-16) |
| `unit` | `VARCHAR(20)` | no | |
| `source` | `VARCHAR(20)` | no | `EIA` or `FRED` |
| `collected_at` | `TIMESTAMPTZ` | no | When this price was first stored or last changed |

Unique: `uq_market_prices_symbol_date_source` on (`symbol`, `observation_date`, `source`).

**Saving a row that already exists:** update `price` and `collected_at` only if the price is different. Otherwise leave the row untouched (D-13).

### `meta.pipeline_runs`

One row per loader run. Insert it with status `running` at the start and update it at the end.

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | `BIGSERIAL` | no | Primary key |
| `started_at` | `TIMESTAMPTZ` | no | |
| `finished_at` | `TIMESTAMPTZ` | yes | Null while running |
| `status` | `VARCHAR(10)` | no | `running`, `success` or `failed`, enforced by a check constraint |
| `rows_inserted` | `INTEGER` | no | Default 0 |
| `rows_updated` | `INTEGER` | no | Default 0 |
| `error_message` | `TEXT` | yes | Names the symbols that failed. Never contains an API key. |

### `mart.fact_market_prices` (view)

The only object the app reads. One row per `symbol` and `observation_date`.

**One row per date:** the unique key includes `source` (TRD 6), so the database alone does not prevent two rows for a symbol and date. The rule holds because each symbol has exactly one provider (section 1, D-01), and `SERIES` in `ingestion/models.py` is the only place a provider is assigned. `analytics/metrics.py` raises `ValueError` if a series has a repeated date (section 5). Giving a symbol a second provider is a contract change (D-21).

**Null** in the table below means whether the data can contain a null. PostgreSQL reports every view column as nullable in `information_schema.columns`. The "no" values hold because the view selects the columns of `raw.market_prices` unchanged, where those columns are `NOT NULL`. To check them, read the table's columns, or count nulls in the view's data. Do not use the view's catalog entry (D-20).

| Column | Type | Null |
|---|---|---|
| `symbol` | `VARCHAR(20)` | no |
| `observation_date` | `DATE` | no |
| `price` | `NUMERIC(18,6)` | no |
| `currency` | `VARCHAR(3)` | yes |
| `unit` | `VARCHAR(20)` | no |
| `source` | `VARCHAR(20)` | no |
| `collected_at` | `TIMESTAMPTZ` | no |

It has no returns column: Python calculates every metric in Stage 1 (D-00, D-09).

### `meta.schema_migrations` (internal)

`python -m db.setup` uses it to remember which files in `db/migrations/` have been applied. It is not an interface. No other code reads it, and neither `oil_loader` nor `oil_app` has any right on it (D-19).

| Column | Type | Null | Notes |
|---|---|---|---|
| `name` | `TEXT` | no | Primary key. The file name, for example `0001_initial_schema.sql`. |
| `applied_at` | `TIMESTAMPTZ` | no | Default `now()` |

A schema change is a new numbered file in `db/migrations/`. An applied file is never edited (NFR-011).

### Roles

| Role | Used by | Rights |
|---|---|---|
| `postgres` | `db.setup` and `db.seed_test_data` only | Owner |
| `oil_loader` | Loader | `SELECT`, `INSERT`, `UPDATE` on the two tables, and use of their sequences |
| `oil_app` | Analytics Service | `SELECT` on `mart.fact_market_prices`. Nothing in `raw` or `meta`. |

Neither application role has any right on `meta.schema_migrations`. Neither may create objects or temporary tables.

## 3. Settings

All settings are environment variables. The code loads `.env` without overwriting variables that are already set, so a value set for one process wins.

| Variable | Value in `.env.example` | Used by |
|---|---|---|
| `FRED_API_KEY`, `EIA_API_KEY` | empty | Loader |
| `DB_HOST` | `127.0.0.1` | all |
| `DB_PORT` | `5434` | all, and Docker Compose |
| `DB_NAME` | `oil_stock` | Loader, Analytics Service |
| `TEST_DB_NAME` | `oil_stock_test` | `db.setup`, `db.seed_test_data`, tests |
| `DB_ADMIN_PASSWORD` | empty | Docker Compose, `db.setup`, `db.seed_test_data` |
| `DB_LOADER_PASSWORD` | empty | `db.setup`, Loader |
| `DB_APP_PASSWORD` | empty | `db.setup`, Analytics Service |
| `LOADER_MAX_RETRIES` | commented out, optional | Loader. Retries after a failed request. Default 3, and 0 means none. |
| `APP_TODAY` | commented out | Analytics Service, tests only |

**Port:** every connection passes host and port explicitly. If `DB_PORT` is missing, use 5434. Never fall back to 5432: another PostgreSQL server may be running there.

**Test database:** tests start the app as a new process with `DB_NAME` set to the value of `TEST_DB_NAME`. Integration tests do the same for the code they call. Tests and `db.seed_test_data` must refuse to run if that name does not end in `_test`.

**Today:** `APP_TODAY` is a date such as `2025-07-01`. If it is not set, today is the current date in UTC. An invalid value is an error, not ignored. Never set it in `.env`.

## 4. Loader

| Function | Returns | Raises |
|---|---|---|
| `ingestion.fred.fetch_prices(symbol: str, start: date, session: requests.Session)` | `list[Observation]` | `ProviderError` |
| `ingestion.eia.fetch_prices(symbol: str, start: date, session: requests.Session)` | `list[Observation]` | `ProviderError` |
| `ingestion.store.save_observations(conn: psycopg.Connection, observations: Sequence[Observation])` | `SaveResult(inserted: int, updated: int)` | |

`ingestion/models.py` defines these types. `Observation` is a frozen dataclass with the columns of `raw.market_prices` except `id`; `price` is a `Decimal`.

- **Tests** pass their own `session` that returns recorded responses. `save_observations` leaves the commit to the caller.
- **EIA** sends the price as text. Convert it. **FRED** sends `"."` for a missing value. Skip it, and never store it as 0. Skip a null value from either provider.
- **Start date:** worked out for each symbol. 2017-01-01 when the symbol has no stored rows (D-05). Otherwise 30 days before the symbol's last stored date (D-13), but never before 2017-01-01.
- **Errors:** on network errors, 429 and 5xx, retry with a growing pause up to `LOADER_MAX_RETRIES` times (FR-006). The default of 3 means 4 requests in total: the first one and 3 retries. Then raise `ProviderError`. Do not retry other 4xx errors. Error messages and log lines must not contain the API key.
- **Invalid setting:** if `LOADER_MAX_RETRIES` is not a whole number of 0 or more, the loader stops with an error that names the variable.
- **One symbol failing** does not stop the others. The run is then `failed` and the exit code is 1. Finding nothing new is a `success`.

## 5. Analytics Service

The app calls only the functions in `analytics/service.py`. Types, errors and constants are in `analytics/models.py`. Formulas, boundaries and rounding are in `METRICS.md`.

### `analytics/models.py`

```python
INSTRUMENTS: dict[str, Instrument]     # keys are symbols, in standard order
MIN_PAIRED_RETURNS = 30
ROLLING_WINDOWS = (30, 60, 90)

# Every data class below is a frozen dataclass. The error classes at the end are normal exceptions.
class Instrument:
    display_name: str
    outdated_limit_days: int

class LatestPrice:
    symbol: str
    status: Literal["current", "outdated", "no_data"]
    # All of the following are None when status is "no_data".
    price: float | None
    change: float | None               # also None with only one observation
    change_pct: float | None           # also None when METRICS.md says n/a
    currency: str | None               # also None for indices
    unit: str | None
    observation_date: date | None
    age_days: int | None
    collected_at: datetime | None      # UTC

class CorrelationStats:
    coefficient: float | None          # None when there is insufficient data
    insufficient_reason: Literal["too_few_pairs", "no_variation"] | None
    period_start: date | None          # first price used; None when paired_returns is 0
    period_end: date | None            # last price used; None when paired_returns is 0
    paired_returns: int                # n: valid pairs only
    excluded_pairs: int
    unmatched_dates: int

class PairCorrelation:
    symbol_a: str                      # standard order
    symbol_b: str
    stats: CorrelationStats

class Comparison:
    base_date: date                    # rebased prices are 100 here
    end_date: date                     # last shared date
    unmatched_dates: int               # across all selected instruments
    prices: pd.DataFrame               # shared dates from base_date on
    rebased: pd.DataFrame              # same shape as prices
    change_pct: dict[str, float | None]
    correlations: list[PairCorrelation]  # every pair of the selected instruments

class RollingCorrelation:
    window: int
    values: pd.Series                  # one value per window, NaN for a gap
    stats: CorrelationStats            # for the whole range

class AnalyticsError(Exception): ...
class DatabaseUnavailableError(AnalyticsError): ...
class InsufficientDataError(AnalyticsError):
    found: int
    required: int
```

- A DataFrame or Series has a sorted `DatetimeIndex` named `observation_date` without a time zone. DataFrame columns are symbols in standard order. Values are `float64`.
- Percentages are in percent units: `2.5` means 2.5%. Nothing is rounded; the app rounds for display.

### `analytics/service.py`

```python
def get_today() -> date: ...
def get_latest_prices(today: date) -> list[LatestPrice]: ...
def compare_prices(symbols: Sequence[str], start: date, end: date) -> Comparison: ...
def get_correlations(start: date, end: date) -> list[PairCorrelation]: ...
def get_rolling_correlation(
    symbol_a: str, symbol_b: str, start: date, end: date, window: int
) -> RollingCorrelation: ...
```

| Function | Result | `InsufficientDataError` when |
|---|---|---|
| `get_today` | `APP_TODAY`, or the current UTC date | never |
| `get_latest_prices` | Always five items, in standard order | never |
| `compare_prices` | One call gives the chart, the changes and all pair correlations | fewer than 2 shared dates from the base date on |
| `get_correlations` | 15 items: the 10 pairs, plus each instrument with itself for the matrix diagonal | never |
| `get_rolling_correlation` | The line and its details | `paired_returns` is below `window` |

- **Too few returns for a correlation is not an error.** `compare_prices` and `get_correlations` return `coefficient=None` with a reason, so one weak pair does not hide the rest.
- `start` and `end` are both included.
- **`DatabaseUnavailableError`:** every function except `get_today` raises it when a connection or query fails or a database setting is missing. Its message is exactly `Market data is temporarily unavailable`, with no technical details; those go to the log, without the password. The page does not show this message: it shows its own `db_error` text (section 6). The connection timeout is 3 seconds.
- **`ValueError`:** unknown or repeated symbols, fewer than two symbols, start after end, or a window that is not in `ROLLING_WINDOWS`. The app checks the selection first, so a user never sees this.
- No caching in Stage 1. It would hide a database failure.

### `analytics/metrics.py`

Pure calculations: no database, no environment variables, no current date. Each price series has a date index and contains only that instrument's observations.

```python
def daily_returns(prices: pd.Series) -> pd.Series: ...
    # Same index as the input. NaN for the first date and for excluded returns.
def correlate(prices_a: pd.Series, prices_b: pd.Series) -> CorrelationStats: ...
def rolling_correlation(
    prices_a: pd.Series, prices_b: pd.Series, window: int
) -> pd.Series: ...                    # accepts any window of 2 or more
def rebase(prices: pd.DataFrame) -> pd.DataFrame: ...
    # Input: shared dates only. Output starts at the base date.
def is_outdated(observation_date: date, today: date, limit_days: int) -> bool: ...
```

- `rolling_correlation` and `rebase` raise `InsufficientDataError` as in the table above.
- Two prices for the same date in one series raise `ValueError`. This is a data error, which the database and the single provider per symbol should prevent.

## 6. Pages

| Page | Path | `h1` text |
|---|---|---|
| Market Overview (start page) | `/` | `Market Overview` |
| Price Comparison | `/price_comparison` | `Price Comparison` |
| Correlation Analysis | `/correlation_analysis` | `Correlation Analysis` |

The sidebar links have the same texts as the headings.

**Keys:** `key="x"` becomes the CSS class `st-key-x`. Widgets get the key directly. Every result goes in its own `st.container(key=...)`. A text in `code` below is the **complete** visible text of that container, so put labels outside it. A container exists only when it has something to show.

Number and date formats are in `METRICS.md`, section 1. The hyphen is the minus sign.

### Market Overview

One set per instrument. `{SYMBOL}` is a symbol from section 1, for example `overview_BRENT_price`.

| Container key | Text |
|---|---|
| `overview_{SYMBOL}_price` | `77.90 USD per barrel` or `4,100.00 index points` |
| `overview_{SYMBOL}_change` | `-4.10 (-5.00%)`, `-54.98 (n/a)` or `n/a` |
| `overview_{SYMBOL}_observation_date` | `2025-06-24` |
| `overview_{SYMBOL}_collected_at` | `2025-07-01 06:00 UTC` |
| `overview_{SYMBOL}_status` | See messages |

With no data, only the status is shown.

### Price Comparison

| Widget key | Widget | At the start |
|---|---|---|
| `cmp_instruments` | `st.multiselect`, display names | empty |
| `cmp_start_date` | `st.date_input`, one date | empty (`value=None`) |
| `cmp_end_date` | `st.date_input`, one date | empty (`value=None`) |
| `cmp_compare` | `st.button`, "Compare" | |

Nothing is calculated until Compare is pressed. Changing a selection hides the old result.

| Container key | Content |
|---|---|
| `cmp_chart` | Plotly line chart of the rebased prices |
| `cmp_summary` | `Base date: 2024-01-02. Last shared date: 2024-02-15. Unmatched dates: 0.` |
| `cmp_change_{SYMBOL}` | `+2.50%` or `n/a`, one per selected instrument |
| `cmp_pair_{A}_{B}_coefficient` | `0.60`, one per pair. Missing when data is insufficient. |
| `cmp_pair_{A}_{B}_details` | Details line, see below |
| `cmp_pair_{A}_{B}_message` | Only when data is insufficient. See messages. |
| `cmp_message` | Problem with the whole request. See messages. |

**Details line:** `Period: 2024-01-02 to 2024-02-15. Paired returns: 32. Excluded pairs: 0. Unmatched dates: 0.` When there are no paired returns, it starts with `Period: none.`

### Correlation Analysis

There is no button. Results update after every change.

| Widget key | Widget | At the start |
|---|---|---|
| `corr_instrument_a` | `st.selectbox`, display names | Brent |
| `corr_instrument_b` | `st.selectbox`, display names | S&P 500 |
| `corr_start_date` | `st.date_input`, one date | today minus 365 days |
| `corr_end_date` | `st.date_input`, one date | today |
| `corr_window` | `st.radio`, options `30`, `60`, `90` | 30 |

| Container key | Content |
|---|---|
| `corr_matrix` | Plotly heatmap of all five instruments for the dates. Each cell shows its value as text, or `n/a`. Its hover text has the two display names, the value and the details line of that pair. |
| `corr_pair_coefficient` | `0.60`. Missing when data is insufficient. |
| `corr_pair_details` | Details line, as above |
| `corr_pair_message` | Only when data is insufficient. See messages. |
| `corr_rolling_chart` | Plotly line chart |
| `corr_rolling_summary` | `Window: 60 paired returns. Windows: 66. Latest value: 0.42.` The latest value is `n/a` if the last window is a gap. The period and counts for this chart are those in `corr_pair_details`, because both use the same pair and dates. |
| `corr_rolling_message` | Only when there are too few returns for the window. See messages. |
| `corr_message` | Problem with the whole request. See messages. |

On both pages, allow dates from 2017-01-01 to today.

### Messages

Exact texts. The numbers and names are examples.

| Case | Container | Text |
|---|---|---|
| TC-06 | `cmp_message` | `Select at least two instruments to compare.` |
| TC-07 | `cmp_pair_{A}_{B}_message`, `corr_pair_message` | `Insufficient data for Brent and S&P 500: 29 paired returns, at least 30 needed.` |
| TC-08, a date is missing | `cmp_message` | `Select both a start date and an end date.` |
| TC-08, dates reversed | `cmp_message`, `corr_message` | `The start date must be on or before the end date.` |
| TC-08, no usable data in the range | `cmp_message` | `Not enough shared data for this selection. Choose other dates or instruments.` |
| TC-09 | `overview_{SYMBOL}_status` | `Outdated: 21 days old, limit 12 days` |
| Otherwise | `overview_{SYMBOL}_status` | `Current` or `No data available` |
| TC-10, every page | `db_error` | `Market data is temporarily unavailable. Please try again later.` |
| Returns do not vary | `cmp_pair_{A}_{B}_message`, `corr_pair_message` | `Insufficient data for Brent and S&P 500: the returns do not vary.` |
| Too few for the window | `corr_rolling_message` | `Insufficient data for this window: 45 paired returns, at least 60 needed.` |
| Same instrument twice | `corr_message` | `Select two different instruments.` |

- Show one message for the whole request at a time. Check the instruments first, then missing dates, then their order, then the data.
- When `cmp_message` or `corr_message` is shown, no results are shown.
- When `db_error` is shown, the page still has its heading and the sidebar, but no results.
- On Price Comparison, `db_error` can appear only after Compare is pressed, because the page does not read the database before that. On the other two pages it appears when the page opens.

### Selenium notes

Checked with a small trial app on Streamlit 1.68.0, Plotly 7.2.0 and Selenium 4.55.0 in headless Chrome.

- **Dates:** click the first `[role="spinbutton"]` inside the key, type the digits as `20250203`, then press Escape. Enter and Tab leave the calendar open and the date unsaved.
- **Empty dates:** only a date field that starts empty can be cleared. One with a start value returns to its last date. This is why the Price Comparison dates start empty.
- **Multiselect:** click the `input`, type the name, click the matching `[role="option"]`. Press Escape to close the list.
- **Charts:** wait for `svg` inside the container. Heatmap values can be read from `svg text`.
- **Waiting:** wait for the expected container or text. `[data-testid="stApp"]` has `data-test-script-state="notRunning"` when the page is idle, but this is not enough alone, because it can still be idle just after a click.
- **Do not use `st.dataframe` for a result a test reads.** It draws on a canvas, so its text is not on the page.

## 7. Ports and commands

| Port | Used for |
|---|---|
| 5434 | PostgreSQL in Docker (inside the container: 5432), open to this computer only |
| 8501 | The app |
| 8502 | The app under test |
| 8503 | The app under test without a database (TC-10) |

Ports 5432 and 5433 can belong to other PostgreSQL servers. Never stop or change those.

Run everything from the project folder.

| Command | What it does |
|---|---|
| `docker compose up -d --wait db` | Starts PostgreSQL |
| `python -m db.setup` | Creates both databases, the roles and the tables. Safe to repeat. |
| `python -m db.seed_test_data` | Empties the test database and loads the fixed data |
| `python -m ingestion.load` | Loads real prices into `DB_NAME` |
| `python -m streamlit run app/main.py --server.address 127.0.0.1 --server.port 8501` | Starts the app |
| `python -m pytest` | Runs all tests and writes `tests/reports/report.html` |
| `python -m pytest tests/ui tests/e2e` | Runs the Selenium tests only |

- Use `python -m streamlit`, not `streamlit`, so that the app can import `analytics`.
- The tests start and stop the app themselves, with `--server.headless true`. The app is ready when `/_stcore/health` returns `ok`.
- **TC-10** starts the app on 8503 with `DB_PORT` set to a port where nothing is listening. No database is stopped.
- A test that writes to the test database (TC-14) runs `db.seed_test_data` again afterwards.

## 8. Proposed for Stage 2a (not in force)

**Status:** proposal of 2026-12-21. Based on D-26 to D-37 and ADR-001. The proposals in T-301, T-303, T-305 and T-308 to T-310 may change it. The user approves those proposals, and then T-302 freezes the result into sections 1 to 7. Items marked **(T-301)** wait for the metric definitions.

### 8.1 Instruments (changes section 1)

Standard order, with the four new instruments appended (D-31, ADR-001; the user has not approved this yet):

| Symbol | Display name | Currency | Unit | Provider | Series ID | Outdated after |
|---|---|---|---|---|---|---|
| `BRENT` | Brent | `USD` | `barrel` | `EIA` | `RBRTE` | 12 days |
| `WTI` | WTI | `USD` | `barrel` | `EIA` | `RWTC` | 12 days |
| `SP500` | S&P 500 | null | `index_points` | `FRED` | `SP500` | 5 days |
| `NASDAQ` | NASDAQ Composite | null | `index_points` | `FRED` | `NASDAQCOM` | 5 days |
| `VIX` | VIX | null | `index_points` | `FRED` | `VIXCLS` | 5 days |
| `DJIA` | Dow Jones | null | `index_points` | `FRED` | `DJIA` | 5 days (D-34) |
| `NIKKEI225` | Nikkei 225 | null | `index_points` | `FRED` | `NIKKEI225` | 5 days (D-34) |
| `DGS10` | US 10-year Treasury yield | null | **`percent`** (new unit value) | `FRED` | `DGS10` | 5 days (D-34) |
| `DTWEXBGS` | US dollar index (broad) | null | `index_points` | `FRED` | `DTWEXBGS` | 12 days (D-34) |

- A symbol never contains `_`.
- `percent` is a new value of `unit`. `VARCHAR(20)` already fits it, so the table does not change.
- **Market instruments** on Oil Impact are every symbol except `BRENT` and `WTI`. Whether `DGS10` and `DTWEXBGS` are included is **(T-301)**, D-29 and D-32.
- **Real data in Git:** no real `DJIA` or `NIKKEI225` values or screenshots of them (D-30). `DGS10` and `DTWEXBGS` wait for the user's answer to D-30, question 1.

### 8.2 Database (adds to section 2)

New migration `db/migrations/0002_pipeline_run_history.sql`. Applied files are never edited (NFR-011), so `0001` stays as it is.

**`mart.pipeline_run_history` (view, new):** the columns of `meta.pipeline_runs` unchanged, so that the app can read loader runs without any right in `meta` (D-28).

| Column | Type | Null |
|---|---|---|
| `id` | `BIGINT` | no |
| `started_at` | `TIMESTAMPTZ` | no |
| `finished_at` | `TIMESTAMPTZ` | yes |
| `status` | `VARCHAR(10)` | no |
| `rows_inserted` | `INTEGER` | no |
| `rows_updated` | `INTEGER` | no |
| `error_message` | `TEXT` | yes |

- "Null" describes the data, as for the other view (D-20).
- **Rights:** `oil_app` gets `SELECT` on `mart.pipeline_run_history`. It still has no right in `raw` or `meta`. `oil_loader` does not change.
- `mart.fact_market_prices`, `raw.market_prices` and `meta.pipeline_runs` do not change.
- **Test database:** `db.seed_test_data` also loads fixed rows into `meta.pipeline_runs`: at least one `success`, one `failed` with an error message, and one `running` row older than the incomplete limit (D-35). The exact rows are part of T-304.

### 8.3 Settings (section 3)
No new variable.

### 8.4 Loader (section 4)
No change to any function signature. `SERIES` in `ingestion/models.py` gets the four new symbols of 8.1, so `python -m ingestion.load` loads nine symbols. Every rule in section 4 applies to them. FRED's `"."` is skipped, which matters for `DGS10` on bond-market holidays.

### 8.5 Analytics Service (changes and adds to section 5)

**Changes to Stage 1 entries**

| Entry | Stage 1 | Stage 2a |
|---|---|---|
| `INSTRUMENTS` | 5 symbols | 9 symbols, order of 8.1 |
| `get_latest_prices` | always five items | always one item per instrument: nine |
| `get_correlations` | 15 items | 45 items: 36 pairs and 9 diagonal cells. Whether `DGS10` is included, or uses another daily change, is **(T-301)**. |

No Stage 1 signature, type or error changes.

**Proposed additions.** The names are final unless the T-305 proposal argues otherwise. The fields marked **(T-301)** follow the metric definitions.

```python
# analytics/models.py
VOLATILITY_WINDOWS = (30, 60, 90)
LEAD_LAG_DAYS = (0, 1, 2, 3, 4, 5)
OIL_SYMBOLS = ("BRENT", "WTI")
INCOMPLETE_RUN_MINUTES: int            # (T-301), D-35

class VolatilitySeries:
    symbol: str
    window: int
    values: pd.Series                  # one value per window, NaN for a gap; unit (T-301)
    latest: float | None
    insufficient_reason: Literal["too_few_returns"] | None
    period_start: date | None
    period_end: date | None
    returns_used: int
    excluded_returns: int

class LeadLagPoint:
    lag: int                           # trading days after the oil return; the step is (T-301)
    stats: CorrelationStats            # same rules as section 5

class LeadLag:
    oil_symbol: str
    market_symbol: str
    points: list[LeadLagPoint]         # one per LEAD_LAG_DAYS, in that order

class LargeMoveDay:                    # fields (T-301)
    observation_date: date
    oil_return: float
    market_returns: dict[str, float | None]

class LargeMoves:
    oil_symbol: str
    threshold: float                   # meaning and unit (T-301)
    days: list[LargeMoveDay]           # newest first
    average_returns: dict[str, float | None]

class PipelineRun:
    id: int
    started_at: datetime               # UTC
    finished_at: datetime | None
    status: Literal["running", "success", "failed"]
    shown_status: Literal["running", "success", "failed", "incomplete"]   # D-35
    rows_inserted: int
    rows_updated: int
    error_message: str | None

class PipelineStatus:
    latest_run: PipelineRun | None
    last_success: PipelineRun | None   # FR-036: status "success" only
    recent_runs: list[PipelineRun]     # newest first

class InstrumentFreshness:
    symbol: str
    source: str | None
    status: Literal["current", "outdated", "no_data"]
    observation_date: date | None
    collected_at: datetime | None
    age_days: int | None
    outdated_limit_days: int
```

```python
# analytics/service.py
def get_volatility(symbols: Sequence[str], start: date, end: date, window: int) -> list[VolatilitySeries]: ...
def get_lead_lag(oil_symbol: str, start: date, end: date) -> list[LeadLag]: ...     # one per market instrument
def get_large_move_days(oil_symbol: str, start: date, end: date) -> LargeMoves: ...
def get_pipeline_status(now: datetime, limit: int = 20) -> PipelineStatus: ...
def get_data_freshness(today: date) -> list[InstrumentFreshness]: ...              # nine items
```

```python
# analytics/metrics.py: pure, as in section 5
def rolling_volatility(prices: pd.Series, window: int) -> pd.Series: ...
def lagged_correlation(oil_prices: pd.Series, market_prices: pd.Series, lag: int) -> CorrelationStats: ...
def large_move_days(oil_prices: pd.Series, market_prices: pd.DataFrame, threshold: float) -> list[LargeMoveDay]: ...
```

- **Errors:** as in section 5. `DatabaseUnavailableError` with the same message. `ValueError` for an unknown symbol, a non-oil `oil_symbol`, a window not in `VOLATILITY_WINDOWS`, or start after end. Too little data is **not** an error. It is reported in the result, as for correlations.
- **Time:** `get_pipeline_status` takes `now`, so that tests can fix it. A new `get_now()`, with an optional `APP_NOW` test setting, is **(T-305)** and would be a section 3 change.
- No caching, as in section 5.

### 8.6 Pages (adds to section 6)

| Page | Path | `h1` text |
|---|---|---|
| Market Overview | `/` | `Market Overview` |
| Price Comparison | `/price_comparison` | `Price Comparison` |
| Correlation Analysis | `/correlation_analysis` | `Correlation Analysis` |
| Volatility (new) | `/volatility` | `Volatility` |
| Oil Impact (new) | `/oil_impact` | `Oil Impact` |
| Data Pipeline Monitoring (new) | `/pipeline_monitoring` | `Data Pipeline Monitoring` |

Sidebar links in this order, with the heading texts. The analysis pages come first and the administrator page last.

**Prefixes:** `vol_`, `impact_`, `mon_`. Every rule of section 6 applies: widgets take the key directly, each result has its own container, a `code` text is the complete text of its container, and `db_error` has the same text. Charts are Plotly and are found by `svg` inside the container. Do not use `st.dataframe` for anything a test reads.

**Existing pages**
- **Market Overview:** the same five `overview_{SYMBOL}_*` keys for each of the nine symbols. The instruments may be shown in visual groups, in standard order inside each group. `DGS10` text formats are **(T-301)**, for example `4.99%` for the value.
- **Price Comparison:** `cmp_instruments` offers nine names. `cmp_start_date` and `cmp_end_date` still start empty. No new widget.
- **Correlation Analysis:** `corr_matrix` has nine rows and columns. Defaults stay Brent and S&P 500, today minus 365 days, today and 30. No new widget.

**Volatility.** No button. It updates after every change, like Correlation Analysis.

| Widget key | Widget | At the start |
|---|---|---|
| `vol_instruments` | `st.multiselect`, display names | Brent, S&P 500 |
| `vol_start_date` | `st.date_input` | today minus 365 days |
| `vol_end_date` | `st.date_input` | today |
| `vol_window` | `st.radio`, `30`, `60`, `90` | 30 |

| Container key | Content |
|---|---|
| `vol_chart` | Plotly line chart, one line per selected instrument |
| `vol_latest_{SYMBOL}` | Latest value, format **(T-301)**, for example `32.10%` |
| `vol_details_{SYMBOL}` | `Period: 2025-01-02 to 2025-06-30. Returns used: 120. Excluded returns: 0.` |
| `vol_message_{SYMBOL}` | Only when there are too few returns for the window |
| `vol_message` | Problem with the whole request |

**Oil Impact.** No button.

| Widget key | Widget | At the start |
|---|---|---|
| `impact_oil` | `st.radio`, `Brent`, `WTI` | Brent |
| `impact_start_date` | `st.date_input` | today minus 365 days |
| `impact_end_date` | `st.date_input` | today |

| Container key | Content |
|---|---|
| `impact_notice` | Exact text **(T-301)**. It must say that correlation is not causation and that nothing here is a forecast or investment advice (D-29). Always shown, also with `impact_message`. |
| `impact_leadlag_chart` | Plotly heatmap: rows are market instruments in standard order, columns are lags `0` to `5`. Each cell shows its value as text, or `n/a`. Hover text: the two names, the lag, the value and the details line. |
| `impact_leadlag_{SYMBOL}_{LAG}_details` | Details line of section 6 for that cell, for example `impact_leadlag_SP500_1_details` |
| `impact_moves_summary` | Number of large-move days and the threshold, text **(T-301)** |
| `impact_moves_table` | Static table (`st.table` or HTML), one row per large-move day, newest first |
| `impact_moves_average_{SYMBOL}` | Average return of the instrument on those days, `+0.25%` or `n/a` |
| `impact_moves_message` | Only when there is no large-move day in the range |
| `impact_message` | Problem with the whole request |

**Data Pipeline Monitoring.** No widgets. It reads the database when the page opens.

| Container key | Content |
|---|---|
| `mon_latest_status` | `Success`, `Failed`, `Running` or `Incomplete` (D-35) |
| `mon_latest_started_at` | `2025-07-01 06:00 UTC` |
| `mon_latest_finished_at` | `2025-07-01 06:02 UTC`, or `Not finished` |
| `mon_latest_rows` | `Inserted: 120. Updated: 3.` |
| `mon_latest_error` | The stored error message. Only when there is one. |
| `mon_last_success` | `2025-07-01 06:02 UTC`, the finish time of the last `success` run, or `No successful run yet` |
| `mon_runs` | Static table of recent runs, newest first |
| `mon_freshness_{SYMBOL}_source` | `EIA` or `FRED` |
| `mon_freshness_{SYMBOL}_observation_date` | `2025-06-24` |
| `mon_freshness_{SYMBOL}_collected_at` | `2025-07-01 06:00 UTC` |
| `mon_freshness_{SYMBOL}_status` | The same texts as `overview_{SYMBOL}_status` |
| `mon_message` | `No loader runs recorded yet.` when the table is empty |

**Proposed messages,** to be completed in T-302:

| Case | Container | Text |
|---|---|---|
| No instrument selected | `vol_message` | `Select at least one instrument.` |
| Dates reversed | `vol_message`, `impact_message` | `The start date must be on or before the end date.` |
| Too few returns for the window | `vol_message_{SYMBOL}` | `Insufficient data for Brent: 45 returns, at least 60 needed.` (the count rule is **(T-301)**) |
| Too few pairs at a lag | cell text `n/a`, and its details line | |
| No large-move day | `impact_moves_message` | `No large oil moves in this period.` |
| No runs | `mon_message` | `No loader runs recorded yet.` |
| Database unavailable | `db_error` | As section 6, on every new page when it opens |

### 8.7 Ports and commands (section 7)
No change. The app under test, TC-10 and the commands stay the same. `python -m db.setup` applies `0002` like any other migration.

### 8.8 What T-302 must also change outside this file
- `SEQUENCE_FLOW.md`: "five indicators" in step 3 and in "Changes from the original diagram", the test-case table and the course table. The user approved this document, so the user approves the change.
- `METRICS.md`: owned by the Financial Analyst (T-301).
- `TEST_STRATEGY.md` and `TEST_CASES.md`: owned by the QA Engineer (T-306).

## Changes

| Date | Section | Change | Affected | Migration |
|---|---|---|---|---|
| 2026-12-21 | 2 | Added `meta.schema_migrations` as an internal table that no application role can read (D-19) | Data Engineer, QA Engineer | None. It already exists and the rights already match. |
| 2026-12-21 | 2 | "Null" for the view now describes the data, not PostgreSQL's catalog (D-20) | QA Engineer | None. No test reads the view's catalog entry. |
| 2026-12-21 | 2 | Wrote down that one row per symbol and date rests on one provider per symbol (D-21) | Data Engineer, Financial Analyst | None |
| 2026-12-21 | 4 | Start date: worked out for each symbol, never before 2017-01-01 | Data Engineer | None. This describes what the loader already does. |
| 2026-12-21 | 5 | The message of `DatabaseUnavailableError` is now stated exactly: `Market data is temporarily unavailable` | Financial Analyst, QA Engineer | None. `analytics/service.py` already raises this text and `tests/unit/test_service.py` already checks it. Found in the QA check of T-002. |
| 2026-12-21 | 8 (new) | Added "Proposed for Stage 2a": nine instruments, `percent` unit, view `mart.pipeline_run_history`, new service functions, three new pages with the `vol_`, `impact_` and `mon_` keys. **Not in force.** Sections 1 to 7 are unchanged. (D-26 to D-37, ADR-001) | everyone | None now. T-302 moves the approved parts into sections 1 to 7. Each Stage 1 entry that changes then gets its own row here, and T-303 to T-311 carry out the migration. |
