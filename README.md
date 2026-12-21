# Oil & Stock Market Intelligence Platform

A Streamlit dashboard that shows oil prices (Brent, WTI) next to stock market indicators (S&P 500, NASDAQ Composite, VIX) and how they move together. It shows correlation; it does not claim that oil causes market moves.

This is an academic project. The course deliverable is the **test strategy, the test cases and the Selenium automation of the main user flow**. The app exists so that there is something real to test.

**What is built (Stage 1):** a Python loader for FRED and EIA, PostgreSQL in Docker, three Streamlit pages (Market Overview, Price Comparison, Correlation Analysis), and unit, integration and Selenium tests.

## How it works

```mermaid
flowchart LR
    FRED["FRED API"] --> Loader["Loader (ingestion/)"]
    EIA["EIA API"] --> Loader
    subgraph DB["PostgreSQL in Docker"]
        Raw["raw.market_prices"]
        Runs["meta.pipeline_runs"]
        Mart["view mart.fact_market_prices"]
    end
    Loader --> Raw
    Loader --> Runs
    Raw --> Mart
    Mart -->|"read-only role"| Service["Analytics Service (analytics/)"]
    Service --> App["Streamlit app (app/): 3 pages, Plotly charts"]
    App --> User["User in the browser"]
```

The loader fetches daily prices from FRED and EIA and saves them in `raw.market_prices`, with one row per run in `meta.pipeline_runs`. The app reads only the view `mart.fact_market_prices`, through the Analytics Service, which uses a database role that can only read that view. The service calculates returns and correlations in Python, and the three Streamlit pages draw them with Plotly. The step-by-step sequence diagram of the main user flow is in [docs/SEQUENCE_FLOW.md](docs/SEQUENCE_FLOW.md).

How the tests attach to it:

```mermaid
flowchart LR
    Unit["Unit tests (tests/unit)"] --> Code["analytics/ and ingestion/ code, no database"]
    Integration["Integration tests (tests/integration)"] --> Data["Test database with the Analytics Service and the loader"]
    Selenium["Selenium UI and e2e tests (tests/ui, tests/e2e)"] --> Browser["Streamlit app in headless Chrome"]
```

The end-to-end test TC-03 walks the whole sequence flow in Chrome, from opening the dashboard to reading the correlation.

## Course deliverables

| Deliverable | Where |
|---|---|
| Main user flow (sequence diagram) and which test covers each step | [docs/SEQUENCE_FLOW.md](docs/SEQUENCE_FLOW.md) |
| Test strategy | [docs/testing/TEST_STRATEGY.md](docs/testing/TEST_STRATEGY.md) |
| Test cases TC-01 to TC-15 | [docs/testing/TEST_CASES.md](docs/testing/TEST_CASES.md) |
| Test execution report (final run: 174 passed, 0 failed; TC-03 passed three times in a row) | [docs/testing/TEST_EXECUTION_REPORT.md](docs/testing/TEST_EXECUTION_REPORT.md) |
| Defect report | [docs/testing/defects/](docs/testing/defects/) |
| Screenshots from the test runs | [docs/testing/screenshots/](docs/testing/screenshots/) |
| Selenium script of the main flow (TC-03) | [tests/e2e/test_main_flow.py](tests/e2e/test_main_flow.py) |
| Other Selenium tests | [tests/ui/](tests/ui/) |
| HTML report of your own run | `tests/reports/report.html`, written by every `python -m pytest` run (not in Git) |

The specifications are in `docs/` (`BRD.docx`, `TRD.docx`, `SRS.docx`). Shared interfaces are in [docs/CONTRACTS.md](docs/CONTRACTS.md), metric formulas in [docs/METRICS.md](docs/METRICS.md), and decisions on gaps in the specs in [docs/REQUIREMENTS_REVIEW.md](docs/REQUIREMENTS_REVIEW.md).

## What you need

**Tested setup:** Windows 11 with Python 3.11 (3.11.5), Docker Desktop and Google Chrome. No other operating system or Python version was tried.

- **Python 3.11.** Check with `py -3.11 --version`.
- **Docker Desktop**, running.
- **Google Chrome.** The tests use Chrome only; no other browser was tried.
- **Git.**
- **A short folder path.** Windows limits file paths to 259 characters unless long paths are turned on, and the install writes files up to about 170 characters deep inside the project folder. Keep the project folder's full path under about 90 characters, for example by cloning into `C:\projects\`.
- **Free ports:** 5434 (PostgreSQL), 8501 (the app), 8502 and 8503 (the app while the tests run). The project never uses 5432 or 5433, so another PostgreSQL server there is not a problem.
- **Internet** only for installing, for the one-time browser driver download, and for loading real data. The tests and the offline demo need no internet after that.
- **Two free API keys**, only for loading real data (not for the tests):
  - FRED: https://fred.stlouisfed.org/docs/api/api_key.html
  - EIA: https://www.eia.gov/opendata/ (register to get a key by email)

## Setup

Run every command in **PowerShell**, from the project folder. Every `python` command after step 1 must run with the project's virtual environment active, that is, with a prompt that starts with `(.venv)`.

### 1. Get the code and install

Open PowerShell in a folder with a short path, such as `C:\projects` (create it first with `mkdir C:\projects`, then `cd C:\projects`). Then run:

```powershell
git clone https://github.com/Imanbek-Mashrapov/Oil---Stock-Market-Intelligence-Platform.git
cd Oil---Stock-Market-Intelligence-Platform
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -c "import streamlit, selenium, pandas, psycopg, pytest; print('install ok')"
```

The install calls the virtual environment's own Python (`.\.venv\Scripts\python.exe`), so the packages go into the project's `.venv` folder and never into the Python installed on your computer. Do not shorten it to `python -m pip install`: if the virtual environment is not active, that installs into your computer's Python and can break other programs there.

**Check the install:** it must show no `ERROR` line, `pip check` must print `No broken requirements found.`, and the last line must print `install ok`. If any of these is missing, **stop** and see [Troubleshooting](#troubleshooting). `pip check` alone is not enough: it checks only the packages that were installed, so it also passes after an install that stopped half way.

Then activate the virtual environment:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
.\.venv\Scripts\Activate.ps1
```

The first line allows PowerShell to run the activation script in **this window only**. It changes no permanent setting and ends when you close the window.

**Check before you go on:** the prompt must now start with `(.venv)`. If it does not, **stop**: every later `python` command would use another Python. See [Troubleshooting](#troubleshooting).

Run these two lines, and do the `(.venv)` check, in **every new PowerShell window** before any `python` command. In Command Prompt the activation step is `.venv\Scripts\activate.bat` alone (no policy line).

### 2. Settings and keys

```powershell
Copy-Item .env.example .env
notepad .env
```

Fill in the empty values:
- `DB_ADMIN_PASSWORD`, `DB_LOADER_PASSWORD`, `DB_APP_PASSWORD`: choose three different passwords, letters and digits only.
- `FRED_API_KEY`, `EIA_API_KEY`: your two keys. You can leave them empty if you only want to run the tests or the offline demo.

The keys and passwords go **only into `.env`**. Git ignores that file. Never commit it, and never put a key in any other file. Leave `APP_TODAY` commented out.

### 3. Start the database

```powershell
docker compose up -d --wait db
python -m db.setup
```

The first command starts PostgreSQL 17 on `127.0.0.1:5434` and returns when it is healthy. The second creates the real database (`oil_stock`), the test database (`oil_stock_test`), the roles and the tables. It is safe to run again.

## Load real data

```powershell
python -m ingestion.load
```

This loads daily prices from 2017-01-01 to today into `oil_stock`: Brent and WTI from EIA, the S&P 500, NASDAQ Composite and VIX from FRED. The first load takes a few seconds and stores about 12,500 prices. Running it again only adds new prices and corrects changed ones; it never creates duplicates. Exit code 0 means every instrument loaded. Exit code 1 means at least one failed; the log names it, and the others are still saved.

## Start the app

```powershell
python -m streamlit run app/main.py --server.address 127.0.0.1 --server.port 8501
```

Open http://127.0.0.1:8501. Stop the app with Ctrl+C. Use `python -m streamlit`, not `streamlit`. If Streamlit asks for an email address on its first start, press Enter to skip.

On some computers Streamlit shows a notice at the top right of the page with the buttons **Install** and **Don't show again**. It can cover the **End date** field and the **Compare** button on Price Comparison. Close it with its **x**. Do not press **Install**: it adds files to the project folder.

## Run the tests

```powershell
python -m pytest
```

This runs all unit, integration and Selenium tests (about 1.5 to 2 minutes) and writes `tests/reports/report.html`. Use `python -m pytest`, not `pytest`.

- The database container must be running (step 3). The tests load the fixed test data into `oil_stock_test` themselves, and start and stop their own copy of the app on ports 8502 and 8503. They never touch `oil_stock`, and they do not need the API keys.
- Chrome runs headless, so no browser window appears.
- **Browser driver:** the first Selenium run downloads the ChromeDriver that matches your Chrome (Selenium does this itself). Run the tests once with internet; after that they need no internet. When Chrome updates, the next run downloads a new driver.
- If a Selenium test fails, a screenshot is saved in `tests/reports/screenshots/` and shown in the HTML report.

To run only the Selenium tests: `python -m pytest tests/ui tests/e2e`.

## Demo walkthrough

The main flow is TC-03 in [docs/SEQUENCE_FLOW.md](docs/SEQUENCE_FLOW.md): open the dashboard, see the latest prices, compare Brent with the S&P 500 over a date range, and read the correlation.

### With real data

Load real data and start the app on 8501 as above, then:

1. **Market Overview** (start page): five cards, one per instrument, each with the latest price, the change from the previous observation, the observation date, when it was collected, and `Current` or `Outdated`.
2. **Price Comparison** (sidebar): choose `Brent` and `S&P 500`, pick a start and an end date, press **Compare**. The chart shows both prices rebased to 100 on the first shared date. Below it: the change of each instrument, the correlation coefficient of their daily returns, and the details line (period, paired returns, excluded pairs, unmatched dates).
3. **A negative case:** remove one instrument and press **Compare**: `Select at least two instruments to compare.`
4. **Correlation Analysis** (sidebar): the matrix of all five instruments for the last 365 days, the Brent and S&P 500 coefficient, and the rolling correlation chart. Switch the window between 30, 60 and 90 and the chart updates.

### Without internet, on the test database

The fixed test data gives known results, so the numbers can be checked against [TC-03](docs/testing/TEST_CASES.md#tc-03). Open a **separate PowerShell window** in the project folder and activate the virtual environment:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
.\.venv\Scripts\Activate.ps1
```

Check that the prompt starts with `(.venv)`. If it does not, stop (see [Troubleshooting](#troubleshooting)). Then run:

```powershell
python -m db.seed_test_data
$env:DB_NAME = "oil_stock_test"
$env:APP_TODAY = "2025-07-01"
python -m streamlit run app/main.py --server.address 127.0.0.1 --server.port 8501
```

`APP_TODAY` fixes "today" to the date the test data was made for. On Price Comparison, choose `Brent` and `S&P 500`, 2024-01-02 to 2024-02-15, and press **Compare**. Expected: coefficient `0.60`, Brent `+296.76%`, S&P 500 `-56.61%`, and the details line `Period: 2024-01-02 to 2024-02-15. Paired returns: 32. Excluded pairs: 0. Unmatched dates: 0.`

Close this window when you are done, so that the two settings do not reach a later command such as the loader.

### The automated flow

```powershell
python -m pytest tests/e2e
```

This runs TC-03 in headless Chrome against the test data (about 10 seconds once the driver is cached). Open `tests/reports/report.html` to show the result.

## Data licence: S&P 500

S&P does not allow the S&P 500 series to be reproduced without permission (see the notes on the [FRED SP500 series](https://fred.stlouisfed.org/series/SP500)). The app is therefore meant to run **locally only**, and it should not be hosted publicly with real data.

No real S&P 500, NASDAQ or VIX values are committed to Git. The test data in `db/test_data/` and the FRED response in `tests/unit/responses/` are made up, and screenshots of the app on real data are kept locally, not in the repository. The only real prices in the repository are a few EIA oil prices, which are US government data in the public domain. They appear in tests and project documents, for example the negative WTI price of 20 April 2020 and a few recent Brent and WTI prices quoted in test records.

## Not built yet (Stage 2)

The specifications in `docs/` describe more than Stage 1 delivers. These parts are **not built** and are planned for Stage 2 only:

- Kafka between the loader and PostgreSQL
- dbt models and data tests
- Airflow scheduling and run history
- the Data Pipeline Monitoring page
- Dubai crude and volatility metrics

In Stage 1 the loader is run by hand, and the app reads a plain SQL view in the `mart` schema.

## Known limits

- Tested only on Windows 11 with Python 3.11, and only with Chrome.
- The project folder needs a short path (under about 90 characters), because of the Windows path limit.
- FRED provides about 10 years of daily S&P 500 history, so real data starts in 2017.
- The loader runs only when you start it; prices are as fresh as the last load.
- Each new PowerShell window needs the two activation lines from step 1 (`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force`, then `.\.venv\Scripts\Activate.ps1`) and the `(.venv)` check before any `python` command.

## Troubleshooting

- **The prompt does not start with `(.venv)` after activation:** do not run any `python` command in that window. Make sure you are in the project folder and that `.venv` exists (step 1). If `Set-ExecutionPolicy` reports that the setting is overridden by a policy at a more specific scope, your computer's policy is managed by an administrator; use Command Prompt and `.venv\Scripts\activate.bat` instead.
- **The install stops with an `OSError` such as `[WinError 206]` (filename too long) or `No such file or directory`, or the import check prints `No module named ...` instead of `install ok`:** the project folder's path is too long for Windows, so the install stopped half way. Delete the cloned folder, clone again into a short folder such as `C:\projects\`, and start step 1 again.
- **`No module named ...` when you run a `python -m` command:** if the prompt does not start with `(.venv)`, the virtual environment is not active in this window; run the two activation lines from step 1. If the prompt does start with `(.venv)`, the install is incomplete; run the import check from step 1 and see the entry above.
- **The tests stop with "The test database is not ready":** start Docker Desktop, then run `docker compose up -d --wait db` and `python -m db.setup`.
- **A port is in use:** free 5434, 8501, 8502 and 8503. Do not stop or change a PostgreSQL server on 5432 or 5433; this project does not use them.
- **`python -m db.setup` fails with a password error after you changed `DB_ADMIN_PASSWORD`:** the Docker volume keeps the password it was first created with. `docker compose down -v` deletes the volume and **all loaded data**; then start again from step 3 and reload the real data.

## Project structure

```text
.
├── README.md                          # this file
├── .env.example                       # settings template; copy it to .env (not in Git) and fill it in
├── .gitignore                         # keeps .env, .venv and test reports out of Git
├── docker-compose.yml                 # PostgreSQL 17 on 127.0.0.1:5434
├── requirements.txt                   # packages for the loader and the app
├── requirements-dev.txt               # adds the test packages (PyTest, Selenium)
├── pytest.ini                         # test order and the HTML report
├── .streamlit/config.toml             # page colors and Streamlit settings
│
├── ingestion/                         # Loader: FRED and EIA into PostgreSQL
│   ├── load.py                        # entry point: python -m ingestion.load
│   ├── fred.py                        # S&P 500, NASDAQ Composite, VIX
│   ├── eia.py                         # Brent, WTI
│   ├── client.py                      # shared requests, retries, key redaction
│   ├── store.py                       # saves prices without duplicates
│   └── models.py                      # instruments and their providers
│
├── db/                                # Database
│   ├── setup.py                       # python -m db.setup: databases, roles, tables
│   ├── connection.py                  # settings from .env, database connections
│   ├── migrations/0001_initial_schema.sql   # raw, meta and mart schemas
│   ├── seed_test_data.py              # python -m db.seed_test_data: loads the fixed test data
│   └── test_data/
│       ├── market_prices.csv          # made-up prices with known results
│       └── generate.py                # writes market_prices.csv; run only to change the data on purpose
│
├── analytics/                         # Analytics Service (read-only database role)
│   ├── service.py                     # the functions the pages call
│   ├── metrics.py                     # returns, correlation, rebasing (pure calculations)
│   └── models.py                      # result types, errors, constants
│
├── app/                               # Streamlit app
│   ├── main.py                        # entry point, sidebar navigation
│   ├── market_overview.py             # page 1: latest price of each instrument
│   ├── price_comparison.py            # page 2: rebased prices and correlation
│   ├── correlation_analysis.py        # page 3: correlation matrix and rolling correlation
│   ├── charts.py                      # Plotly figures
│   ├── components.py                  # page parts shared by the pages
│   ├── formatting.py                  # number, date and message texts
│   └── theme.py, styles.css, logo.svg # colors and look
│
├── tests/
│   ├── conftest.py                    # loads the test data, starts the app, opens Chrome
│   ├── pages.py                       # Selenium helpers: open, choose, read
│   ├── unit/                          # calculations, service and loader, no database (TC-11, TC-12, TC-15)
│   ├── integration/                   # service and loader with the test database (TC-13, TC-14), app health check
│   ├── ui/                            # Selenium, one page at a time (TC-01, TC-02, TC-04 to TC-10)
│   └── e2e/test_main_flow.py          # Selenium, the whole sequence flow (TC-03)
│
└── docs/
    │   [course deliverables]
    ├── SEQUENCE_FLOW.md               # main user flow and the test for each step
    ├── testing/TEST_STRATEGY.md       # what is tested, at which level, and how
    ├── testing/TEST_CASES.md          # TC-01 to TC-15
    ├── testing/TEST_EXECUTION_REPORT.md   # results of the final run
    ├── testing/defects/               # defect reports
    ├── testing/screenshots/           # screenshots from the test runs
    │
    │   [specifications]
    ├── BRD.docx, TRD.docx, SRS.docx   # the authoritative documents
    ├── specs/                         # text copies of the three documents
    │
    │   [project records]
    ├── ROADMAP.md                     # stages, tasks and their status
    ├── REQUIREMENTS_REVIEW.md         # gaps in the specifications and the decision on each
    ├── CONTRACTS.md                   # shared interfaces: tables, functions, widget keys
    ├── METRICS.md                     # metric formulas with worked examples
    └── tasks/                         # one record per task
```
