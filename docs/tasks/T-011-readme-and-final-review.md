# T-011: README and final review

- **Status:** done (2026-12-21)
- **Owner:** Project Manager
- **Stage:** 1
- **Major component:** no

## Objective
Another person can set up, run and demonstrate the project without help.

## Requirements
NFR-011, NFR-012, NFR-016, D-00, and "Stage 1 is done when" in `ROADMAP.md`

## Dependencies
T-010.

### Notes from the Stage 1 reviews (2026-12-21)
- The work is not committed. A fresh clone needs a commit first, and the user decides when and how to commit.
- The fresh-clone check is also the first run from a clean commit (T-010) and the first `docker compose up` on an empty volume (T-005). Start from a new clone, or run `docker compose down -v` first.
- The README must say that the tests were run with Chrome only, and that the browser driver must be downloaded once, after which the tests need no internet (T-008, T-009).
- T-001 and T-002 are done. The dependencies are pinned and a fresh install passed `pip check`, but only on Windows with Python 3.11.5. The README must name Python 3.11 and say that other systems were not tried.
- Use `python -m pytest`, not plain `pytest` (T-007 known limits). Ports 5434, 8501, 8502 and 8503 must be free (`CONTRACTS.md` section 7).

## Expected deliverables
- `README.md`: purpose, setup, loading data, starting the app, running the tests, demo steps, known limits
- A final check of `ROADMAP.md`

## Acceptance criteria
- [x] Someone who did not write the README follows it from a fresh clone and reaches a running app and a passing test run. Their notes are in this file.
- [x] The README covers where to get the two free API keys, and how to demonstrate the project without internet using the test database.
- [x] It says that the S&P 500 data may not be republished, so the app runs locally only.
- [x] It lists Kafka, dbt, Airflow and pipeline monitoring as Stage 2, not as existing features.
- [x] `git ls-files` lists no key, `.env`, test report, or real S&P 500, NASDAQ or VIX values. A few real EIA oil prices in tests and project documents are allowed (D-24), and the README says so. *(Reworded on 2026-12-21 after DEF-003; it said "no ... real market data". "Test fixtures and test documents" widened to "tests and project documents" after the DEF-003 retest.)*
- [x] All five items under "Stage 1 is done when" are checked, each with a link to its evidence.

---

## Proposed implementation
*(Implementer, for major components.)* Approach, files, risks, and changes suggested to the acceptance criteria.
**Approved by the user:** no

## Handoff
*(Implementer.)* What changed, commands run with real output, what was not run, known limits.

**2026-12-21, Project Manager.** The work was committed and pushed before this step: `b242228` on `main` (`origin/main`). The user accepted the defaults: the README tester is the QA Engineer, working from a fresh clone and using only the README. D-22 stands (no TC-16).

**What changed**
- `README.md` (new, not committed). Sections: purpose; course deliverables and where they are; what you need (Windows 11 and Python 3.11 as the only tested setup, Chrome only, Docker Desktop, ports 5434 and 8501 to 8503, where to get the two free keys); setup (clone, venv with PowerShell and Command Prompt activation, `.env` from `.env.example`, database); loading real data; starting the app; running the tests (driver downloaded once, then no internet); demo walkthrough (real data, offline on the test database with the TC-03 numbers, and `python -m pytest tests/e2e`); S&P 500 licence; Stage 2 parts not built; known limits; troubleshooting; project layout.
- Every project command is taken from `CONTRACTS.md` section 7 or from `TEST_CASES.md` "Setup T". The others are standard tool commands: `git clone`, `py -3.11 -m venv`, `Activate.ps1`, `Copy-Item`, `notepad`, `Set-ExecutionPolicy -Scope Process`, and `docker compose down -v` (troubleshooting only, with a warning that it deletes all loaded data).
- `ROADMAP.md`: T-011 is `in-qa`, and "Where the project stands" says the work is committed.

**Commands run**

| Command | Result |
|---|---|
| Every relative link in `README.md` checked with `test -e` | 13 of 13 exist. The anchor `#tc-03` exists (`TEST_CASES.md` line 104). |
| Case-insensitive search of `README.md` for the names of the AI tooling used to write it | No match |
| `git ls-files \| grep -i -E "\.env$\|api_key\|report\|\.html$"` | Only `docs/testing/TEST_EXECUTION_REPORT.md`, which is a document, not a test report. No `.env`, no key file, no `report.html`. |
| `git ls-files docs/testing/screenshots \| grep real` | `real-data-correlation-analysis.png`, `real-data-market-overview.png`, `real-data-price-comparison.png`. See "Open question" below. |

**Not run:** none of the README's setup steps. I did not clone, install, start a container, load data, start the app or run the tests. The fresh-clone run is the QA check.

**Checked against the docs, not run:** the expected TC-03 numbers (`TEST_CASES.md`), the e2e run time of about 10 s (`TEST_EXECUTION_REPORT.md` section 11), the full run time of about 95 to 100 s (sections 2 and 11), the load of 12568 prices in about 7 s (T-006), and that `python -m pytest` seeds `oil_stock_test` itself (`tests/conftest.py`, `pytest_collection_finish`).

**For the QA check on this computer.** Read this before starting:
1. **Docker project name.** `docker-compose.yml` sets `name: oil-stock-market`, so a clone in any folder uses the **same** container and the **same** volume as the original folder. The volume is then not empty, and `docker compose down -v` in the clone would delete the real data of the original folder. For the check, set the project name for that PowerShell window only, before any `docker compose` command, so that the clone gets its own empty volume: `$env:COMPOSE_PROJECT_NAME = "oil-stock-readme-check"`. Record that you did this; it is the only step that is not in the README.
2. **Port 5434.** The original container holds 5434. Run `docker compose stop` in the original folder first. This keeps its volume and data. Afterwards, in the clone window (with the project name still set), `docker compose down -v` removes only the check's volume. Then run `docker compose up -d --wait db` in the original folder to bring the original back. Do not touch servers on 5432 or 5433.
3. **Keys.** You may not open `.env` or `*_api_key.txt`. For the real-data step, copy the original `.env` file into the clone with `Copy-Item` without opening it, and record that README step 2 was done this way. Its passwords work, because the check's volume is new.
4. **Port 8501.** Make sure no app from the original folder runs on 8501 to 8503.
5. Write down every place where you had to guess, look elsewhere, or do something the README did not say. Those are README defects.

**Open question for the user (not a README change). Decided on 2026-12-21: option (b), see D-23.** The three screenshots were removed from Git with `git rm --cached` and added to `.gitignore`; they are kept locally for the defence, not in the repository. They remain in the history of `b242228`; rewriting the history was not chosen. The real index values are being removed from `TEST_EXECUTION_REPORT.md`. The `README.md` row that pointed to real-data screenshots and its licence section were updated to match. The original question follows.

Three committed screenshots, `docs/testing/screenshots/real-data-*.png`, show real S&P 500 values from FRED, and they are pushed to `origin/main`. Criterion 5 says no real market data in Git, and D-05 ("Licensing") says the S&P 500 series may not be reproduced without permission. A few values shown in a screenshot for a test report are probably a small risk, but it is the user's call. Options: (a) keep them, and keep the repository private; (b) remove them in a new commit and keep them outside Git for the defence (they stay in the history of `b242228`); (c) crop or blur the S&P 500 and NASDAQ values. Recommendation: (a) if the repository is private, otherwise (b). The same question applies to the real prices quoted in `TEST_EXECUTION_REPORT.md` section 5.

**Known limits of the README:** it covers Windows and PowerShell only. The fresh-clone check runs on the same computer as development, so Docker Desktop, Chrome and a cached ChromeDriver are already present; a truly new computer was not tried.

**2026-12-21, Project Manager: fixes after the QA fail (DEF-002, DEF-003, DEF-004).** Only `README.md` and documents I own changed. No code, test, migration or `CONTRACTS.md` command changed, and nothing was committed.

*What changed in `README.md`*
- **DEF-002, "Setup".** New opening sentence: every `python` command after step 1 needs a prompt that starts with `(.venv)`. Step 1 now installs with the virtual environment's own interpreter: `.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt`, followed by `.\.venv\Scripts\python.exe -m pip check`, with a warning not to shorten it to `python -m pip install`. Activation is a separate block, `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force` then `.\.venv\Scripts\Activate.ps1`, followed by a hard check: "the prompt must now start with `(.venv)`. If it does not, **stop**". The same two lines and check are required in every new window. The offline demo (formerly line 123) now has its own activation block and the check before its commands. Known limits (formerly line 165) names the two lines and the check. Troubleshooting has two new entries: no `(.venv)` after activation (including a managed execution policy, with Command Prompt as the way out), and `No module named ...`.
  - Why the explicit interpreter only for the install: the install is the one step that writes outside the project. With it, a blocked activation can no longer put packages into the system Python. The later commands keep the `python -m ...` form of `CONTRACTS.md` section 7 and of the message in `tests/conftest.py`, and are protected by the `(.venv)` check. So `CONTRACTS.md` is unchanged (section 7 has no install command).
  - `-Force` was added to `Set-ExecutionPolicy` because it is the form QA ran successfully, and it avoids a confirmation question that QA could not test (DEF-002, "Not verified").
- **DEF-003, "Data licence: S&P 500".** The sentence "No market data is committed to Git" is replaced: no real S&P 500, NASDAQ or VIX values are committed; the test data and the FRED fixture are made up; real-data screenshots are local only; the only real prices in Git are a few public-domain EIA oil prices, four WTI prices from April 2020 in `tests/unit/responses/eia_rwtc.json` (a negative-price test) and a few Brent and WTI prices in the execution report. Decision recorded as **D-24** in `REQUIREMENTS_REVIEW.md` (option (a) of DEF-003). Criterion 5 above is reworded to match.
- **DEF-004, "Start the app".** New paragraph: Streamlit may show a notice with **Install** and **Don't show again** that can cover the End date field and the Compare button; close it with **x**; do not press **Install**, it adds files to the project folder.

*Commands run*

| Command | Result |
|---|---|
| `git grep -n -E "\b[1-9][0-9]{3,4}\.[0-9]{2}\b" -- docs tests db` (looking for index-sized values) | Only the made-up FRED fixture values `4100.50` and `4120.25` and the test-database values in `tests/integration/test_database_reads.py` (`3750.59`, `11494.70` for 2025-06-30, from `db/test_data/`). No real index value found. |
| `git ls-files` filtered to non-code files | Data files: `db/test_data/market_prices.csv` (made up), `tests/unit/responses/fred_sp500.json` (made up), `tests/unit/responses/eia_rwtc.json` (real EIA, allowed by D-24). Tracked screenshots are test-data screenshots; no `real-data-*.png`. |
| `sed -n '138,142p;205,208p' docs/testing/TEST_EXECUTION_REPORT.md` | Brent `83.33` and WTI `77.73 USD per barrel` (EIA); the S&P 500 row says "value not reproduced". Matches the new README sentence. |
| Every relative link in `README.md` checked with `test -e` | 11 of 11 distinct paths exist. |
| `grep -n -E '^## Troubleshooting' README.md` and the `(#troubleshooting)` links | The heading exists (line 191); the anchor is used on lines 64 and 145. Whether the GitHub anchor resolves was not checked in a browser. |
| `grep -n -E "^\s*python -m pip\|Activate.ps1\|Set-ExecutionPolicy\|python.exe" README.md` | No bare `python -m pip` line is left. The install (lines 49 and 50) uses `.\.venv\Scripts\python.exe`. The policy line comes before every `Activate.ps1` in a code block (lines 58 and 59, 141 and 142). |
| Case-insensitive search of `README.md`, `REQUIREMENTS_REVIEW.md`, this file and DEF-002 to DEF-004 for the names of the AI tooling | No match, after an older row of this table that quoted the search pattern was reworded. |

*Not run:* none of the changed README steps. I did not create a virtual environment, run `Set-ExecutionPolicy`, install, or start the app. The `#troubleshooting` anchor and the new commands need the QA retest. Not checked: whether `Set-ExecutionPolicy -Scope Process` fails under a managed policy exactly as the new Troubleshooting entry describes; the EIA copyright page was not opened.

*For the retest (QA):* repeat README step 1 in a new Windows PowerShell window with the default execution policy, exactly as written, and confirm that (1) the install goes into `.venv` even before activation (`.\.venv\Scripts\python.exe -m pip check`; and the system Python is untouched), (2) activation works with the policy line and the prompt shows `(.venv)`; then the offline-demo window steps; then criterion 5 against D-24 and the new licence text; then the DEF-004 note. After a pass, tick line 46 of `ROADMAP.md` with a link to the QA section.

**2026-12-21, Project Manager: fixes after the retest (DEF-003 reopened, DEF-005 new).** Only `README.md` and documents I own changed. No code, test or `CONTRACTS.md` command changed, and nothing was committed. QA confirmed that the system Python was repaired by the user (`numpy-1.26.4`, `pandas-2.2.3`) and did not change during the retest, so the earlier note about it is removed.

*What changed in `README.md`*
- **DEF-005, "What you need":** a new item, "A short folder path". It explains the 259-character Windows limit, says the install writes up to about 170 characters deep inside the project folder, and asks for a project path under about 90 characters, for example by cloning into `C:\projects\`.
- **DEF-005, step 1:** a new sentence before the block: open PowerShell in a short folder such as `C:\projects` (`mkdir C:\projects`, then `cd C:\projects`). The block gets a last line, `.\.venv\Scripts\python.exe -c "import streamlit, selenium, pandas, psycopg, pytest; print('install ok')"`. A new paragraph, "**Check the install:**", requires three things: no `ERROR` line, `No broken requirements found.`, and `install ok`. If any is missing, the reader must stop and see Troubleshooting. It also explains that `pip check` alone passes after an install that stopped half way.
- **DEF-005, Troubleshooting:** a new entry for `OSError` / `No such file or directory`, or the import check failing: the path is too long; delete the clone, clone into a short folder, and repeat step 1. The `No module named ...` entry now separates the two causes: no `(.venv)` means activate, and `(.venv)` present means an incomplete install. The README does not mention changing Windows settings.
- **DEF-005, Known limits:** "The project folder needs a short path (under about 90 characters), because of the Windows path limit."
- **DEF-003, "Data licence":** the last sentence no longer claims a complete list. It now reads: "The only real prices in the repository are a few EIA oil prices, which are US government data in the public domain. They appear in tests and project documents, for example the negative WTI price of 20 April 2020 and a few recent Brent and WTI prices quoted in test records."

*Other documents*
- `REQUIREMENTS_REVIEW.md`: the D-24 "Gap" now says "tests and project documents" without claiming a complete list, and its rule says "tests and project documents" too. New **D-25**: may figures calculated from real index data (percentage changes, a rebased value, correlation coefficients in the execution report and the T-011 QA notes) stay in Git? QA raised this in the DEF-003 retest. Recommendation: allow them (option (a)). *Update: the user decided (a) on 2026-12-21; nothing is changed.*
- Criterion 5 above: "test fixtures and test documents" becomes "tests and project documents".

*Commands run*

| Command | Result |
|---|---|
| In Windows PowerShell 5.1, from the original project folder: `.\.venv\Scripts\python.exe -c "import streamlit, selenium, pandas, psycopg, pytest; print('install ok')"` (run from a `.ps1` file in a temporary folder outside the project) | `install ok`, exit 0. The quoting works as written in the README. |
| The same with a module that does not exist (`import streamlit, nosuchmodule_xyz`) | `ModuleNotFoundError: No module named 'nosuchmodule_xyz'`, exit 1, and no `install ok`. So the check fails visibly after an incomplete install. |
| Every relative link in `README.md` checked with `test -e` | 11 of 11 distinct paths exist. |
| `grep -n -E '^## Troubleshooting\|\(#troubleshooting\)' README.md` | Heading on line 198. Links from lines 59 (install check), 70 (activation check) and 151 (offline demo). Not checked in a browser. |
| Case-insensitive search of `README.md`, `ROADMAP.md`, `REQUIREMENTS_REVIEW.md`, this file, DEF-003 and DEF-005 for the AI tooling names, and of `README.md` for registry or long-path settings | No tooling names. The registry key appears only in QA's description in DEF-005, not in the README. |
| Search of `ROADMAP.md` and this file for the old note about a broken system Python | None left. |

*Not run:* a fresh clone, an install in a long or short path, or `mkdir C:\projects`. The import check was run only against the existing, complete project `.venv` and with a made-up missing module, not after a real broken install. The 90-character limit comes from the DEF-005 measurements (167 characters below the project folder) and was not measured again.

*For the retest (QA):* (1) the licence sentence and the D-24 "Gap" against the DEF-003 retest list; (2) step 1 in a long folder path: the install fails, the import check prints `No module named ...` instead of `install ok`, and the Troubleshooting entry leads to a working install in a short path; (3) step 1 in a short path, ending in `install ok`. Then tick `ROADMAP.md` line 46.

## QA verification
*(QA Engineer.)*

**2026-12-21, QA Engineer.** Fresh clone of `https://github.com/Imanbek-Mashrapov/Oil---Stock-Market-Intelligence-Platform.git` at `b242228` into a temporary folder, Windows PowerShell 5.1, Python 3.11.5, Docker Desktop, Chrome (headless). Only the README was used for the steps.

**Deviations from a clean newcomer run, made on purpose:**
- `README.md` was not committed yet. The working copy of `README.md` was copied into the clone as the only added file. During the check, commit `d12ff67` (docs and `.gitignore` only, no code) was pushed, and README lines 18 and 146 were reworded. No setup step changed, so the run stays valid for the current README.
- The clone was made into a folder with a different name, so README line 47 (`cd Oil---Stock-Market-Intelligence-Platform`) was replaced by changing into that folder. `git clone` creates the README's folder name by default.
- Step 2 (`Copy-Item .env.example .env`, `notepad .env`): the original project's `.env` was copied into the clone with a file copy command, without opening or showing it.
- Before every `docker compose` command: `$env:COMPOSE_PROJECT_NAME = "oil-stock-readme-check"`, so that the clone got its own container and a new, empty volume (`Volume oil-stock-readme-check_db_data Created`). The original container was stopped with `docker compose stop` (volume kept), and started again afterwards.
- `Set-ExecutionPolicy -Scope Process Bypass -Force` before activation in every window, after the first attempt failed (DEF-002).
- The demo walkthrough was driven by a headless Selenium script (outside Git) that used the README steps and the keys from `CONTRACTS.md` section 6, and saved screenshots. A Streamlit notice had to be closed first (DEF-004).

**README steps followed**

| README step | Command | Result |
|---|---|---|
| What you need | `py -3.11 --version` | `Python 3.11.5` |
| 1. Install | `py -3.11 -m venv .venv`, `.\.venv\Scripts\Activate.ps1` | **Deviation.** Activation refused (`PSSecurityException`, `UnauthorizedAccess`; all execution policy scopes `Undefined`). The next line of the block, `python -m pip install -r requirements-dev.txt`, then installed into the system Python, not `.venv`. **DEF-002.** |
| 1. Install, again | `Set-ExecutionPolicy -Scope Process Bypass -Force`, activate, `python -m pip install -r requirements-dev.txt`, `python -m pip check` | `python` is `.venv\Scripts\python.exe`. `No broken requirements found.` |
| 2. Settings and keys | `.env` copied (see above) | `git check-ignore -v .env`: `.gitignore:2:.env`. No `APP_TODAY` line is active. |
| 3. Database | `docker compose up -d --wait db` | `Container oil-stock-readme-check-db-1 Healthy`. Databases before setup: `postgres`, `template0`, `template1` only. |
| 3. Database | `python -m db.setup`, twice | First: `oil_stock: 0001_initial_schema.sql`, `oil_stock_test: 0001_initial_schema.sql`, exit 0. Second: `already up to date` for both, exit 0. |
| Load real data | `python -m ingestion.load` | Exit 0 in 7 s. `run=1 status=success inserted=12568 updated=0`. BRENT 2526, WTI 2494, SP500 2504, NASDAQ 2506, VIX 2538. 2017-01-03 to 2026-12-18. |
| Load again | `python -m ingestion.load` | Exit 0 in 4 s. `run=2 status=success inserted=0 updated=0`. `count(*)` = `count(distinct (symbol, observation_date))` = 12568. |
| Start the app | `python -m streamlit run app/main.py --server.address 127.0.0.1 --server.port 8501` | Healthy within about 1 s. No email prompt. Streamlit showed an optional notice that covers the End date field (**DEF-004**). |
| Demo, real data | Steps 1 to 4 of the walkthrough | 16 of 16 checks passed. Overview: five cards, all `Current` (for example Brent `83.33 USD per barrel`, `-0.95 (-1.13%)`, `2026-12-15`). Price Comparison, Brent and S&P 500, 2025-01-02 to 2025-12-31: two lines starting at 100, coefficient `0.21`, changes `-19.42%` and `+16.65%`, details `Period: 2025-01-02 to 2025-12-31. Paired returns: 245. Excluded pairs: 0. Unmatched dates: 11.` Negative case: `Select at least two instruments to compare.` Correlation Analysis: 5 x 5 matrix, pair coefficient `-0.29`, windows 30, 60 and 90 give `Window: 30 ... Windows: 213`, `Window: 60 ... Windows: 183`, `Window: 90 ... Windows: 153`. No program error. |
| Demo, test database | New window: `python -m db.seed_test_data`, `$env:DB_NAME = "oil_stock_test"`, `$env:APP_TODAY = "2025-07-01"`, start the app | `Loaded 679 rows into the test database`. 17 of 17 checks passed. TC-03: coefficient `0.60`, Brent `+296.76%`, S&P 500 `-56.61%`, details `Period: 2024-01-02 to 2024-02-15. Paired returns: 32. Excluded pairs: 0. Unmatched dates: 0.`. These match the README and the hand-worked values in `TEST_CASES.md` (TC-03, steps 11 to 13) and `METRICS.md` section 5. WTI shows `Outdated: 21 days old, limit 12 days`, as TC-09 expects. The network was not disconnected, so "without internet" is not proven; the app made no provider call in this mode. |
| Run the tests | `python -m pytest`, in a new window (`DB_NAME` and `APP_TODAY` not set) | `collected 174 items`, `174 passed in 106.81s (0:01:46)`, exit 0. 0 failed, 0 skipped, no warnings. `tests/reports/report.html` written in the clone. An earlier run with `-p no:cacheprovider` added: `174 passed in 112.54s`. |
| Automated flow | `python -m pytest tests/e2e` | `1 passed in 10.87s`, exit 0. |
| Troubleshooting | Clone's database stopped, `python -m pytest tests/e2e` | `The test database is not ready: connection failed: ... port 5434 failed: Connection refused`, followed by `Run these commands from the project folder, then start the tests again:`. Exit 1. As the README says. |

**Trying to break it**
- **No API keys:** both key lines blanked in the clone's `.env` (with `sed`, without showing the file), then `python -m pytest`: `174 passed in 96.63s`. The tests need no keys, as README line 64 says. The `.env` copy was restored afterwards.
- **Loading twice:** no duplicates (above).
- **Database down:** the clear message above. The test session stopped instead of failing test by test.

| Criterion | Result | Command and evidence |
|---|---|---|
| 1. A fresh-clone run reaches a running app and a passing test run; notes are in this file | **Pass**, with two README defects | See the two tables above. Running app on real data and on the test database, `python -m pytest`: 174 passed, 0 skipped; `python -m pytest tests/e2e`: 1 passed. README defects: DEF-002 (medium, activation blocked, install goes to the system Python), DEF-004 (low, Streamlit notice not mentioned). |
| 2. Where to get the two free keys; offline demo on the test database | **Pass** | README lines 35 to 37 (FRED and EIA key pages), lines 121 to 134 (offline demo). The offline demo was run and gave the TC-03 numbers. Not tested with the network disconnected. |
| 3. S&P 500 may not be republished, so local only | **Pass** | README lines 144 to 146: "The app is therefore meant to run **locally only**." |
| 4. Kafka, dbt, Airflow and pipeline monitoring are Stage 2, not features | **Pass** | README lines 148 to 158 list Kafka, dbt, Airflow, the Data Pipeline Monitoring page, and Dubai crude and volatility as "**not built**", Stage 2 only. Line 7 lists only Stage 1 parts as built. |
| 5. `git ls-files` lists no key, `.env`, real market data or test report | **Fail** | At `d12ff67` (pushed): no key, no `.env`, no `report.html`, no `tests/reports/`; the `real-data-*.png` screenshots are untracked and ignored (`.gitignore:24`). But `tests/unit/responses/eia_rwtc.json` holds four real WTI prices (2020-04-17 to 2020-04-22, including `-36.98`), and `TEST_EXECUTION_REPORT.md` lines 140, 141 and 207 quote real Brent and WTI prices. README line 146 says "No market data is committed to Git". D-23 covers only index values. **DEF-003** (decision needed). |
| 6. All five "Stage 1 is done when" items are checked, each with a link to its evidence | **Fail** (expected at this point) | `ROADMAP.md` lines 42 to 45: four items checked, and each link resolves (`TEST_STRATEGY.md`, `TEST_CASES.md`, `TEST_EXECUTION_REPORT.md`). Line 46, "Another person can start the app and run the tests from the README", is still `[ ]` with "Open: T-011". It can be ticked only after this check passes. |

**Cleanup:** the clone's container and volume were removed (`docker compose down -v` with project `oil-stock-readme-check`: `Volume oil-stock-readme-check_db_data Removed`). The original container was started again with `docker compose up -d --wait db`: `oil-stock-market-db-1 Up (healthy)`, `127.0.0.1:5434`, and `oil_stock` still has 12568 rows (2017-01-03 to 2026-12-18). Every app and browser started for the check was stopped, and ports 8501 to 8503 were free afterwards.

**Not covered:** a truly new computer (Docker Desktop, Chrome and a cached ChromeDriver were already present, so the one-time driver download was not seen); Command Prompt activation; a run with the network disconnected; the README's `notepad .env` editing step (the file was copied instead); the interactive confirmation of `Set-ExecutionPolicy` without `-Force`.

**Verdict: fail.** Criteria 1 to 4 pass, and the README is usable: the app runs and all 174 tests pass from a fresh clone. Criterion 5 fails on the real EIA prices still tracked (DEF-003), and criterion 6 is open until this check passes. Open README defects: DEF-002 (medium), DEF-003 (low), DEF-004 (low). After the fixes, retest steps 1 and the licence text, and tick line 46 of `ROADMAP.md` with a link to this section.

**2026-12-21, QA Engineer: retest of DEF-002, DEF-003 and DEF-004.** As asked, the full fresh-clone run above was not repeated. Fresh clone of `origin/main` (`d12ff67`) in a temporary folder, with the uncommitted `README.md` copied in (SHA-256 identical to the working copy). Each window was a new Windows PowerShell 5.1.26100 process. The execution policy was not changed beforehand (`Undefined` in all five scopes, so `Restricted` in effect).

**Protection of the system Python.** Before and after the retest, the user site-packages of the system Python 3.11 (`%APPDATA%\Python\Python311\site-packages`) were recorded: 220 `*.dist-info` names with their times, 491 top-level entries, 72107 files, total size, newest file, and `py -3.11 -m pip check`. After the retest all of it was **identical**, including `numpy-1.26.4` and `pandas-2.2.3` as restored by the user. `pip check` gave the same two lines before and after (`langchain-classic` and `langchain-community` require `sqlalchemy`, which is not installed). They were there before the retest and are not caused by this project. Nothing was installed with a bare `python`, `py` or `pip`. Every install used the clone's `.venv\Scripts\python.exe`.

**Deviations:** (1) the first attempt, in a folder with the README's name inside a deep temporary folder, failed on the Windows path limit (DEF-005). Step 1 was repeated with `git clone ... osm` and `cd osm`; no other command changed. (2) The offline demo was run in the original project folder, with its `.venv` and its `.env`, against the original container on `127.0.0.1:5434`. The clone had no `.env`, and the database passwords are only there, so `.env` was not copied. (3) The demo page was checked with a headless Chrome script outside Git, using the widget keys of `CONTRACTS.md` section 6. (4) Streamlit, started with the README command (not headless), may have opened a tab in the default browser.

| Step | Command | Result |
|---|---|---|
| Step 1 block | `git clone`, `cd`, `py -3.11 -m venv .venv`, `.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt`, `.\.venv\Scripts\python.exe -m pip check` | Exit 0 in 33 s, `Successfully installed ... streamlit-1.68.0 ...`. `No broken requirements found.` |
| Activation block | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force`, `.\.venv\Scripts\Activate.ps1` | No question, no error. Prompt `(.venv) PS ...>`. `(Get-Command python).Source`, `$env:VIRTUAL_ENV` and `sys.prefix` all point into the clone's `.venv`. Streamlit's location is the clone's `.venv\Lib\site-packages`. |
| Activation skipped | New window: `Activate.ps1` without the policy line, then line 49 | Activation refused (`UnauthorizedAccess`). Line 49 still went to the clone's `.venv` (`Requirement already satisfied: streamlit==1.68.0 in ...\.venv\lib\site-packages`). The policy list in the new window showed `Undefined` everywhere, so the policy line changes nothing permanent. |
| Offline demo window | New window: policy line, `.\.venv\Scripts\Activate.ps1`, `python -m db.seed_test_data`, `$env:DB_NAME = "oil_stock_test"`, `$env:APP_TODAY = "2025-07-01"`, `python -m streamlit run app/main.py --server.address 127.0.0.1 --server.port 8501` | Prompt `(.venv) PS ...\oil_stock_market>`, `python` is the project's `.venv\Scripts\python.exe`. `Loaded 679 rows into the test database`, exit 0. App healthy on 8501. Checks: Market Overview Brent `72.08 USD per barrel`, S&P 500 `3,750.59 index points`; Price Comparison, Brent and S&P 500, 2024-01-02 to 2024-02-15: coefficient `0.60`, Brent `+296.76%`, S&P 500 `-56.61%`, details `Period: 2024-01-02 to 2024-02-15. Paired returns: 32. Excluded pairs: 0. Unmatched dates: 0.`, no program error. **7 of 7 passed.** These are the README values and those of TC-03 and `METRICS.md`. |
| `oil_stock` untouched | MD5 over all rows of `raw.market_prices` and `meta.pipeline_runs`, before and after (read-only `psql` in the container) | Identical: 12568 rows and 4 runs. `oil_stock_test`: 679 rows. |
| DEF-004 note | Same app, Price Comparison at 1366 x 900 | The notice appeared at the top right with **Install** and **Don't show again** and a Close (x) button. It covered the End date field and the Compare button. Closing it with x worked. The note is accurate. |
| DEF-003, criterion 5 | `git ls-files`, plus a search for every real S&P 500, NASDAQ and VIX price from `oil_stock` in all tracked text files and the README | No key, `.env`, test report or real-data screenshot. **No real S&P 500, NASDAQ or VIX value** (0 index matches; the VIX-shaped hits are versions, run times and made-up values). But the README says the only real prices are in `eia_rwtc.json` and the execution report, and real EIA prices are also in `METRICS.md`, unit tests, `TEST_CASES.md`, `REQUIREMENTS_REVIEW.md` and the T-006, T-007 and T-008 task files. Details in DEF-003, "Retest". |

| Criterion | Result | Evidence |
|---|---|---|
| 1. Fresh clone to a running app and a passing test run | **Pass** (from the first check; step 1 and the offline demo again now) | Tables above. New low defect **DEF-005**: in a long folder path the install fails, and the README's `pip check` still prints `No broken requirements found.` |
| 2. The two keys; offline demo on the test database | **Pass** | Offline demo run again with the new activation block: TC-03 values shown. Not tested with the network off. |
| 3. S&P 500 may not be republished; local only | **Pass** | README line 168, unchanged in meaning. |
| 4. Stage 2 parts listed as not built | **Pass** | README lines 172 to 182. |
| 5. No key, `.env`, test report or real index values; EIA prices allowed (D-24), "and the README says so" | **Fail** | The repository part passes. The README's description of where real prices are is wrong (DEF-003, reopened). |
| 6. All five "Stage 1 is done when" items checked | **Fail** (open) | `ROADMAP.md` line 46 is still `[ ]`. It can be ticked only after a pass. |

**Defects:** DEF-002 closed. DEF-004 closed. DEF-003 reopened (low; one README sentence and the D-24 "Gap"). DEF-005 new (low, README).

**Cleanup:** the clone, its `.venv` and the copies of real values used for the search were deleted. The app process and its window were stopped; nothing listens on 8501 to 8503. The original container `oil-stock-market-db-1` is up and healthy on `127.0.0.1:5434`. Ports 5432 and 5433 were not touched. No `.env` or key file was opened or copied.

**Not covered:** Command Prompt with `activate.bat`; a policy managed by an administrator; `Set-ExecutionPolicy` without `-Force`; a run with the network off; the full test suite (not repeated, as agreed); what **Install** in the Streamlit notice writes.

**Verdict: fail.** DEF-002 and DEF-004 are fixed. Criterion 5 still fails on the README's list of real prices (DEF-003); the fix is one sentence. DEF-005 is a new low README defect. After the fixes, retest only the licence sentence, the D-24 "Gap" and the DEF-005 text, then tick `ROADMAP.md` line 46.

**2026-12-21, QA Engineer: second retest (DEF-003 and DEF-005).** Fresh clones of `origin/main` (`d12ff67`) in a temporary folder, with the uncommitted `README.md` copied in (hash identical). Each run was a new Windows PowerShell 5.1 process with the default policy (`Restricted`). No folder was created outside the temporary folder, so `mkdir C:\projects` was not run.

**System Python:** the snapshot of `%APPDATA%\Python\Python311\site-packages` (220 `*.dist-info` names and times, 491 entries, 72107 files, size, newest file) and `py -3.11 -m pip check` were the same before and after this retest, and the same as at the end of the first retest. Every install used a clone's own `.venv\Scripts\python.exe`.

| Step | Command | Result |
|---|---|---|
| Step 1 in a long path (project folder 128 characters) | The README block as written, including the new import line | Install: `ERROR: ... OSError: [WinError 206]` (filename too long), exit 1. `pip check`: `No broken requirements found.` Import line: `ModuleNotFoundError: No module named 'streamlit.proto'`, exit 1, no `install ok`. The new "Check the install" paragraph catches it (no `ERROR`, and `install ok`, both fail). |
| Troubleshooting: delete, clone into a short folder, step 1 again | `Remove-Item -Recurse -Force` on the clone; the block again with `git clone ... o`, `cd o` (67 characters) | Deleted. `Successfully installed ... streamlit-1.68.0 ...`, `No broken requirements found.`, `install ok`, all exit 0. |
| The 90-character limit | The block in a project folder of exactly 90 characters | `install ok`. The longest file in `.venv` was 244 characters. |
| DEF-003 | README licence sentence, D-24 Gap and rule, criterion 5, all checked against the first retest's list; a search of the working tree for all real S&P 500 and NASDAQ prices | The README and D-24 no longer claim a complete list, and "tests and project documents" covers every place found. 0 real index values, including in the changed and new files. |

**Deviation:** the short clone used the folder name `o`, because the temporary folder alone is 65 characters. With the README's folder name the project path would be 106 characters, over the README's own limit. In `C:\projects\` the README's name gives 52 characters.

| Criterion | Result | Evidence |
|---|---|---|
| 1. Fresh clone to a running app and a passing test run | **Pass** | First check: app on real and test data, `python -m pytest` 174 passed, e2e 1 passed. First retest: step 1, activation and offline demo again. This retest: step 1 in a long path fails visibly and the Troubleshooting entry leads to `install ok`. |
| 2. The two keys; offline demo on the test database | **Pass** | First retest: offline demo with the TC-03 values. Not tested with the network off. |
| 3. S&P 500 may not be republished; local only | **Pass** | README "Data licence". |
| 4. Stage 2 parts listed as not built | **Pass** | README "Not built yet (Stage 2)". |
| 5. No key, `.env`, test report or real index values; EIA prices in tests and project documents allowed (D-24), and the README says so | **Pass** | DEF-003, second retest. |
| 6. All five "Stage 1 is done when" items checked, with evidence | **Pass** | `ROADMAP.md` line 46 ticked by QA after this pass, with a link to this section, as the handoff asks. Lines 42 to 45 were checked in the first check, with each link resolving. |

**Defects:** DEF-002, DEF-003, DEF-004 and DEF-005 are closed. No defect is open.

**Cleanup:** all three clones and the copies of real values used for the search were deleted. No app was started in this retest. Nothing listens on 8501 to 8503. The original container `oil-stock-market-db-1` is up and healthy on `127.0.0.1:5434`. Ports 5432 and 5433 were not touched. No `.env` or key file was opened or copied.

**Not covered:** `mkdir C:\projects` itself; deleting the long clone with Explorer; Command Prompt with `activate.bat`; a policy managed by an administrator; a run with the network off; a truly new computer. As agreed, the full test suite was not run again after the README-only changes.

**Verdict: pass.** T-011 goes to `in-review`.

## Review
*(Project Manager.)* Verdict and follow-ups.

**2026-12-21, Project Manager. Verdict: done.**

I reviewed the README as it is now on disk, the defect files DEF-002 to DEF-005, `ROADMAP.md`, and the QA sections above, and I ran my own checks. I did not repeat QA's installs or test runs.

| Criterion | Verdict | Evidence I checked |
|---|---|---|
| 1. Fresh clone to a running app and a passing test run, notes in this file | Met | QA's first check: app on real data and on the test database, `python -m pytest` with 174 passed, e2e 1 passed. First retest: activation and the offline demo with the TC-03 values. Second retest: step 1 in a 128-character path fails visibly (`ERROR`, no `install ok`); the Troubleshooting entry leads to `install ok`; a 90-character path works. Each deviation is recorded and none hides a README gap that is still open. |
| 2. The two free keys; offline demo on the test database | Met | README "What you need" (FRED and EIA key pages) and "Without internet, on the test database". QA ran the demo and got the TC-03 numbers. The network was never disconnected (listed as not covered). |
| 3. S&P 500 may not be republished, so local only | Met | README "Data licence: S&P 500". |
| 4. Kafka, dbt, Airflow and monitoring are Stage 2 | Met | README "Not built yet (Stage 2)", and line 7 lists only Stage 1 parts as built. |
| 5. No key, `.env`, test report or real index values; EIA prices allowed (D-24), and the README says so | Met | My own `git ls-files \| grep -i -E "(^\|/)\.env($\|\.)\|api_key\|key\.txt\|secret\|report\.html\|tests/reports\|real-data"` shows only `.env.example`. QA searched all 9,992 real S&P 500 and NASDAQ price strings and every real VIX price: no index level is tracked. The README licence text matches D-24 and D-25. |
| 6. All five "Stage 1 is done when" items checked, each with evidence | Met | `ROADMAP.md` lines 42 to 46 are all `[x]`. I checked every relative link in `ROADMAP.md`: 9 of 9 resolve, including `tasks/T-011-readme-and-final-review.md#qa-verification` (the heading exists). |

**Contract drift:** none. Every project command in the README code blocks matches `CONTRACTS.md` section 7, compared line by line. `python -m pytest tests/e2e` only selects a subset of the tests and comes from `TEST_CASES.md`. The install line calls `.\.venv\Scripts\python.exe` directly. It is not a contract command, so `CONTRACTS.md` did not change.

**Scope and stack:** only documents changed: `README.md`, `REQUIREMENTS_REVIEW.md` (D-24, D-25), `ROADMAP.md`, this file, and the defect files. No code, test, migration or dependency changed after the final run, so the T-010 final run (174 passed) still stands. No new tool or service. The README adds only standard Windows and Python commands.

**Changed after QA's pass (wording only, no retest needed):** QA suggested it. The Troubleshooting entry for a failed install now names both errors seen: "an `OSError` such as `[WinError 206]` (filename too long) or `No such file or directory`".

**Decisions:** D-23 (the user: no real index values or screenshots of them in Git), D-24 (Project Manager: a few public-domain EIA prices allowed; the user may overrule it), D-25 (the user: figures calculated from real index data are allowed).

**Not covered, accepted as known limits:**
- Command Prompt activation.
- An execution policy managed by an administrator.
- A run with the network disconnected.
- A truly new computer (the one-time driver download was not seen).
- `mkdir C:\projects` itself.
- What Streamlit's **Install** button writes.

The README states that only Windows 11, Python 3.11 and Chrome were tried.

**Before the submission:** `README.md` and DEF-002 to DEF-005 are not tracked yet. `REQUIREMENTS_REVIEW.md`, `ROADMAP.md` and this file are modified but not committed. A reader who clones `origin/main` today gets no README. The user decides when to commit and push.

**Follow-ups (logged in `ROADMAP.md`, none blocks the submission):**
- Try the README's Command Prompt route once.
- Consider `--server.headless true` in the start command, which would hide the Streamlit notice (contract change; frontend owner).
- Open the EIA copyright page once to confirm the source for D-24.
