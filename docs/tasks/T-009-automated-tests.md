# T-009: Automated tests

- **Status:** done
- **Owner:** QA Engineer
- **Stage:** 1
- **Major component:** no

## Objective
One command runs all 15 test cases, including the Selenium test of the complete sequence flow, and four small extra checks.

## Requirements
FR-038 to FR-042, TRD 11, D-17, D-18

## Dependencies
T-004, T-006, T-007, T-008. Uses the fixed data from T-005 and `CONTRACTS.md` sections 3, 6 and 7.

## Expected deliverables
- `tests/e2e/` (TC-03), `tests/ui/` (the other Selenium cases), `tests/integration/` (TC-13, TC-14)
- PyTest configuration

## Acceptance criteria
- [ ] Each of TC-01 to TC-15 has at least one test with the case number in its name, written with two digits (`tc01` to `tc15`). Check with `python -m pytest --collect-only -q`.
- [ ] The four extra checks in the table below pass, and their names contain `extra`.
- [ ] `python -m pytest` runs everything and writes `tests/reports/report.html`.
- [ ] The tests pass without internet access once the browser driver is installed, and refuse to run on a database whose name does not end in `_test`.
- [ ] TC-03 goes through all 16 steps in one browser session, starting at Market Overview.
- [ ] TC-10 uses a separate app process and does not stop any database.
- [ ] After TC-14, the test data is the same as before it.
- [ ] `tests/` contains no `time.sleep`, no automatic retries of failed tests and no skipped test cases.
- [ ] A failed Selenium test saves a screenshot. Show this once with a deliberately wrong expected value, then undo it.
- [ ] Expected values come from `METRICS.md` or a separate calculation, not from the output of `analytics/`.

### Extra checks
These cover gaps without changing the 15 approved cases.

| Check | Level | Expected |
|---|---|---|
| An instrument without prices (FR-037) | Unit or integration | `get_latest_prices` gives it the status `no_data`, and still returns all five instruments |
| Returns that do not vary | Unit | `correlate` gives no coefficient and the reason `no_variation`. Use a flat price. An existing unit test counts if its name is changed. |
| The same instrument twice on Correlation Analysis | Selenium | `corr_message` is `Select two different instruments.` and no results are shown |
| Streamlit health endpoint (D-17, FR-040) | Integration, with Requests | `/_stcore/health` answers 200 with the text `ok` |

---

## Proposed implementation
*(Implementer, for major components.)* Approach, files, risks, and changes suggested to the acceptance criteria.
**Approved by the user:** no

## Handoff
**2026-12-21, second update: the runs on the project's Docker database are done.** PostgreSQL 17.12, container `oil-stock-market-db-1` on `127.0.0.1:5434`, test database `oil_stock_test`, `.venv\Scripts\python.exe`. Neither the tests nor the product code changed since the DEF-001 fix: the SHA-256 of all 44 code, configuration and data files in `analytics/`, `app/`, `db/`, `ingestion/`, `tests/`, `pytest.ini` and `.streamlit/` was the same at the start of this QA session and before the final run.

| Command | Result |
|---|---|
| `python -m pytest --collect-only -q` | `174 tests collected` |
| `python -m pytest -rA`, outside network blocked (`SE_OFFLINE=true`, `HTTP(S)_PROXY=http://127.0.0.1:9`, `NO_PROXY=127.0.0.1,localhost`), 00:41:35 to 00:43:11 UTC | `174 passed in 95.57s`, exit code 0, no warnings summary |
| `python -m pytest` (final full run, T-010), 00:43:21 to 00:44:58 UTC | `174 passed in 95.74s (0:01:35)`, exit code 0, no failed, skipped or warnings, no failure screenshot |
| `python -m pytest tests/e2e`, three times in a row | `1 passed in 10.69s`, `1 passed in 10.79s`, `1 passed in 10.97s` |
| `TEST_DB_NAME=qa_guard_check python -m pytest tests/integration -k tc13` | `Exit: Refusing to run: TEST_DB_NAME must end in _test, but it is 'qa_guard_check'`, exit code 1 |
| A temporary copy of TC-04 expecting `0.61`, run alone, then deleted | `1 failed`: `expected: '0.61'`, `on page: '0.60'`. The screenshot was saved in `tests/reports/screenshots/` and placed in the HTML report. A copy is in `docs/testing/screenshots/t009-failure-screenshot-demo.png`. |

**Data after the runs** (read-only fingerprint: row count and MD5 over every row of `raw.market_prices`):
- `oil_stock_test`: `679|e6759719b90258ceaab1eeceab838e42`, the same before and after
- `oil_stock`: `12568|8deef3a2d2d6474fabf2121900dc445b`, the same before and after
- The database container's start time stayed `2026-12-21T00:07:50Z`, so no test stopped it.

**Not run:** the refusal check with `TEST_DB_NAME=oil_stock`. The permission settings of this session blocked any test command that names the real database, so a made-up name was used. The guard checks only the ending `_test`, before it connects. The "no internet" run blocks outside traffic through proxy settings and Selenium Manager's offline mode; the computer was not physically disconnected.

---

**First update, 2026-12-21: all tests are written. The official run on the project's Docker database is still open,** because Docker was down. Every status in `TEST_CASES.md` stays "Not run".

**Files**
- `pytest.ini`, `tests/conftest.py` (test database, app, browser, screenshots), `tests/pages.py` (page actions)
- `tests/e2e/test_main_flow.py` (TC-03)
- `tests/ui/`: `test_market_overview.py` (TC-01, 02, 09), `test_price_comparison.py` (TC-04, 06, 07, 08), `test_correlation_analysis.py` (TC-05 and an extra check), `test_database_unavailable.py` (TC-10)
- `tests/integration/`: `test_database_reads.py` (TC-13), `test_loading_twice.py` (TC-14), `test_app_health.py` (extra check)
- TC-11, TC-12, TC-15 and two extra checks were already in `tests/unit/`.
- `TEST_CASES.md`: exact values in TC-01, TC-05 and TC-13, calculated from the data file with plain pandas. Step 5 of TC-10 is removed, because it needed a database.
- `TEST_STRATEGY.md`: `DEF-001` names and the four extra checks.

**Run in the project's own environment, without a database**

| Command | Result |
|---|---|
| `python -m pytest` | Stops before the first test with exit code 1 and the message "The test database is not ready", followed by the commands to run |
| `python -m pytest -k "tc10 or tc11 or tc12 or tc15 or extra_no or extra_instrument"` | `66 passed, 108 deselected` |

**Trial run on a temporary PostgreSQL**

This used the unchanged project, `db.setup` and `db.seed_test_data`. The servers were temporary, outside the repository, on ports 5544 and 5545, and are deleted. They were versions 16.4 and 18.1, not the version 17 of `docker-compose.yml`.

| Run | Result |
|---|---|
| First full run, 16.4 | `1 failed, 173 passed`. TC-06 expected a placeholder text that the browser does not report as text. This was a mistake in the test, now corrected. |
| Full run, 18.1 | `174 passed, 1 warning in 95.51s` |
| `python -m pytest tests/e2e`, three times, 18.1 | `1 passed` each time |
| Final full run, 16.4 | `174 passed, 1 warning in 94.61s` |
| `TEST_DB_NAME=oil_stock` | `Refusing to run: TEST_DB_NAME must end in _test, but it is 'oil_stock'` |
| TC-02 and TC-05 with the driver download blocked | `2 passed`, with the driver from the local cache |

**Can the tests fail?** Sixteen copies of the project were broken in one place each, outside the repository. The expected test failed every time, and an unbroken copy passed.

| Change | Tests that failed |
|---|---|
| Returns calculated before the dates are aligned | TC-05 |
| One Part A price changed in the data | TC-03, 04, 05, 06, 07 |
| Minimum of 29 returns instead of 30 | TC-07 |
| End date not included | TC-03, 04, 05, 07, 13 |
| Rolling message missing | TC-05, 07 |
| Window choice ignored | TC-05 |
| Age limit for WTI 30 days | TC-09 |
| Collection time in local time | TC-02 |
| One instrument accepted | TC-06 |
| Reversed dates not checked | TC-08 |
| Chart draws prices, not rebased values | TC-03 |
| Database error shows address and port | TC-10 |
| VIX missing on Market Overview | TC-01, 02, 03, 09 |
| Unchanged rows updated anyway | TC-14 |
| Same instrument accepted | Extra check |
| Matrix rows in reverse order | TC-05 |

**Screenshot on failure:** a copy of TC-04 that expected `0.61` failed with `expected: '0.61'`, `on page: '0.60'`. It saved the screenshot and added it to the HTML report.

**Defects:** none found in the app. One observation for the Financial Analyst: `analytics/service.py`, line 81, causes a pandas deprecation warning about sorting in `pd.concat`. It does not change any result now.

**Still to do once Docker works**

```
docker compose up -d --wait db
python -m db.setup
python -m pytest
python -m pytest tests/e2e
```

Run the last command three times. Ports 8502 and 8503 must be free.

**Known limits**
- The tests load the fixed data themselves at the start, so nobody else should use the test database during a run.
- Chart points are read from Plotly's own data in the browser, not from the pixels.

## QA verification
*(QA Engineer.)*

**This task belongs to the QA Engineer, so this is a check of my own work.** To keep it honest, each criterion below was checked by running or reading the tests again on 2026-12-21, and not taken from the handoff. The Project Manager's review is the independent check.

| Criterion | Result | Command and evidence |
|---|---|---|
| Each of TC-01 to TC-15 has a test with `tc01` to `tc15` in its name (`--collect-only`) | Pass | `python -m pytest --collect-only -q`: 174 tests. Tests per case: tc01 to tc10 1 each, tc11 4, tc12 2, tc13 1, tc14 1, tc15 56. |
| The four extra checks pass and their names contain `extra` | Pass | Collected: `test_extra_no_variation_is_insufficient_data[0]` and `[1]`, `test_extra_instrument_without_prices_is_no_data`, `test_extra_health_endpoint`, `test_extra_same_instrument_twice`. All passed in the final full run. |
| `python -m pytest` runs everything and writes `tests/reports/report.html` | Pass | Final full run: `174 passed in 95.74s`. `tests/reports/report.html` says "174 tests took 00:01:36." and has 174 results `Passed`. |
| Pass without internet once the driver is installed; refuse a database whose name does not end in `_test` | Pass | Run with outside network blocked (Selenium Manager offline, proxies on a closed port, only 127.0.0.1 direct): `174 passed in 95.57s`. No test code uses an outside address: the loader tests use recorded responses through a mounted adapter, and `x.test` is a reserved name. `TEST_DB_NAME=qa_guard_check`: `Refusing to run: TEST_DB_NAME must end in _test ...`, exit 1, before any connection. `db/seed_test_data.py` line 23 has the same guard. Limits: see "Not run" in the handoff. |
| TC-03 goes through all 16 steps in one browser session, starting at Market Overview | Pass | `tests/e2e/test_main_flow.py`: one `browser` fixture, `open_page(browser, app_url, "Market Overview")` first, comments and checks for steps 1 to 16 in order, and only sidebar navigation after that (no new `get`). It passed 3 of 3 times in a row. |
| TC-10 uses a separate app process and does not stop any database | Pass | `tests/conftest.py`, `app_without_database_url`: its own process on 8503 with `DB_PORT=5999`, after checking that 5999 is closed. `grep -rniE "docker|\bstop\b|compose" tests/`: only the help text that tells the user to run `docker compose up -d --wait db`, and two docstrings. Nothing stops a database. The container start time is `2026-12-21T00:07:50Z` before and after all runs, and its status stayed `healthy`. |
| After TC-14 the test data is the same as before | Pass | The test itself compares every row with the rows before it (step 6). Separately, the fingerprint of `oil_stock_test` (`679|e6759719b90258ceaab1eeceab838e42`) is the same before and after the full runs. |
| `tests/` has no `time.sleep`, no automatic retries of failed tests and no skipped test cases | Pass | `grep -rnE "time\.sleep\|sleep\(\|skip\|xfail\|rerun\|flaky" tests/`: no sleep, skip, xfail or rerun. The only hits are test names about loader retries (the product feature) and `test_rolling_window_skips_excluded_pairs`. Plugins: anyio, html, metadata, with no rerun plugin. `pytest.ini` has no reruns option. 0 skipped in every run. **Observation:** `tests/conftest.py` lines 117 to 119 wait for the port to close in a loop without a pause. That is not a `time.sleep`, and it ends after at most 15 s, but it keeps one core busy. Left unchanged so the final run tests the same code. |
| A failed Selenium test saves a screenshot (shown once with a wrong expected value, then undone) | Pass | Temporary `tests/ui/test_qa_tmp_screenshot_demo.py` expecting `0.61`: `1 failed`, `expected: '0.61'` / `on page: '0.60'`. It saved `tests/reports/screenshots/test_tc04_deliberately_wrong_expected_value.png` (the whole page, showing 0.60), and `report.html` had 1 embedded PNG. The file was deleted, and `tests/ui` has its 4 files again. Copy: `docs/testing/screenshots/t009-failure-screenshot-demo.png`. |
| Expected values come from `METRICS.md` or a separate calculation, not from `analytics/` | Pass | The UI and end-to-end tests import nothing from `analytics/`. TC-13 calls the service because the service is what it tests, and compares the result with the data file. Every literal I checked was recalculated without project code (T-003 QA and T-004 QA): TC-01 prices and changes; TC-03/04 0.60, 32, +296.76%, -56.61%, 396.76, 43.39; TC-05 matrix, pair and windows; TC-07 29/30; TC-13 33/121 rows and 7 unmatched. All match. |

**Verdict:** pass

## Review
*(Project Manager.)* Reviewed on 2026-12-21.

**Verdict: done.**

**QA checked its own work.** So I relied less on the QA table and more on checks made outside it:
- **Separate runs on 2026-12-21:** the full suite, `python -m pytest`, gave `174 passed, 1 warning` before the DEF-001 fix (the warning was DEF-001). After QA's final run, `python -m pytest tests/e2e` gave `1 passed in 10.63s`. A search of `tests/` finds no `time.sleep`, skip or xfail. `docs/testing/screenshots/` holds 22 PNG files.
- **My own collection run**, with the HTML option switched off so the final report was not overwritten: `174 tests collected`; tc01 to tc10, tc13 and tc14 one test each, tc11 4, tc12 2, tc15 56, and 5 tests named `extra` for the 4 extra checks.
- **Code I read:** `tests/conftest.py` (the database guard, the app processes, the browser fixture, the screenshot hook), `tests/e2e/test_main_flow.py` and `pytest.ini`.
- **The deliberate-break table** in the handoff: 16 one-place breaks of the product, each caught by the expected test. That is the strongest sign that the tests check something, and it was run before the self-check, on copies outside the repository.

| Criterion | Evidence | Accepted |
|---|---|---|
| 1. `tc01` to `tc15` in test names | My collection run, above | yes |
| 2. Four extra checks pass, named `extra` | 5 collected tests cover the 4 checks (no variation is parametrized twice); all passed in the final run | yes |
| 3. One command runs everything and writes the HTML report | Final run F2: `174 passed in 95.74s`; `report.html` lists 174 `Passed` | yes |
| 4. No internet needed; refuses a database not ending in `_test` | Run F1 with outside traffic blocked: `174 passed`. For the guard, see below. | yes |
| 5. TC-03: 16 steps, one session, starts at Market Overview | I read the test: one `browser` fixture, `open_page(... "Market Overview")` first, steps 1 to 16 in comments and checks, sidebar navigation only. Three passes in a row (report sections 4 and 11), plus a fourth separate pass. | yes |
| 6. TC-10 uses its own app process and stops no database | `app_without_database_url` in `conftest.py`: its own process on 8503 against port 5999, after checking 5999 is closed. The container start time did not change. | yes |
| 7. Test data unchanged after TC-14 | The test compares every row itself; the row-count and MD5 fingerprint of `oil_stock_test` is the same before and after | yes |
| 8. No `time.sleep`, retries or skips | Separate search, QA search, no rerun plugin, 0 skipped in every run | yes |
| 9. A failed Selenium test saves a screenshot | Shown once with `0.61`, then deleted; `t009-failure-screenshot-demo.png` shows the page with `0.60`. The hook in `conftest.py` saves the file and adds it to the HTML report. | yes |
| 10. Expected values from `METRICS.md` or a separate calculation | The UI and end-to-end tests import nothing from `analytics/`; TC-13 calls the service because it tests the service, and compares it with the data file. The literals match the recalculations in T-003 and T-004. | yes |

**The guard was checked with `qa_guard_check`, not `oil_stock`. That is sufficient.** The guard in `pytest_collection_finish` is one string test, `name.endswith("_test")`, made before any connection and before `seed()`. Both `oil_stock` and `qa_guard_check` fail that test the same way, so they take the same branch; no code path treats the real name differently. `db/seed_test_data.py` repeats the same test before it truncates anything, so even a bypass of the first guard would stop there. The first handoff also records the refusal with `TEST_DB_NAME=oil_stock` on a temporary PostgreSQL. Pointing the test suite at the real database to prove the guard would risk the 12568 real rows if the guard were wrong, so blocking that command was the right call.

**Contract drift:** none. Every widget key the tests use matches a key or key pattern in `CONTRACTS.md` section 6, and the ports 8502 and 8503 are those of section 7.

**Scope and stack:** PyTest, Selenium, pytest-html and Requests only. No Stage 2 component is tested.

**Follow-ups (do not block this task)**
- **Busy wait in `tests/conftest.py`, lines 117 to 119.** After an app process stops, the loop polls the port with no pause for up to 15 seconds. It is not a fixed wait, it does not affect any result, and it ends on a condition, so it does not break criterion 8. It wastes CPU during teardown. Owner: QA Engineer, low priority. **Do not change it before the submission:** any change to `tests/` after the final run would require the final full run and TC-03 three times to be repeated. If it is changed later, criterion 8 is about fixed waits in test steps; a short pause inside a loop that waits for a condition, in fixture teardown, is acceptable, and the test strategy should say so. Logged under "Follow-ups after Stage 1" in the roadmap.
- **The "no internet" run blocked traffic through proxy settings** and did not physically disconnect the computer. Acceptable for this criterion. The README (T-011) should say the tests need the browser driver cached once, and then no internet.
