# Test Strategy

**Product:** Oil & Stock Market Intelligence Platform, Stage 1. A web page shows oil and stock market prices and how closely they move together.

**Goal:** show that a user can go from opening the app to a correct comparison of Brent and the S&P 500, and gets a clear message when something is wrong.

**Status:** the strategy, the cases and the automated tests are written. The full test run took place on 2026-12-21, and every case passed. The final run after every fix passed too: 174 passed, 0 skipped, no warnings, and TC-03 three times in a row. See [TEST_EXECUTION_REPORT.md](TEST_EXECUTION_REPORT.md), section 11.

The 15 test cases are in [TEST_CASES.md](TEST_CASES.md). The flow they follow is in [SEQUENCE_FLOW.md](../SEQUENCE_FLOW.md).

## 1. Approach

1. **The main flow comes first.** TC-03 follows all 16 steps of the sequence flow in one browser session.
2. **Known answers.** The test database holds made-up prices whose correlation was worked out by hand: `0.60` from 32 paired returns. A fault in the database, the calculation or the page that changes this number makes the test fail.
3. **Each rule is tested at the lowest level that can show it.** Selenium checks what the user sees. Unit and integration tests check the steps the user cannot see.
4. **Failures are tested too.** TC-06, TC-07, TC-08, TC-10 and TC-15 cover wrong input, too little data, a missing database and provider errors.

## 2. Scope

**Tested in Stage 1:** the Market Overview, Price Comparison and Correlation Analysis pages, the calculations, the database reads, and the loader.

**Not tested in Stage 1:**

| Not tested | Reason |
|---|---|
| Kafka (FR-007 to FR-009, FR-011) | Built in Stage 2 |
| dbt (FR-016, FR-017) | Built in Stage 2 |
| Airflow (FR-003, FR-020 to FR-023) | Built in Stage 2 |
| Pipeline monitoring page (FR-035, FR-036, UC-004) | Built in Stage 2 |
| Dubai crude and volatility | Not decided, Stage 2 |
| Browsers other than Chrome, and mobile screens | Not required |
| Load, security and accessibility testing | Not required. The app runs on one computer. |
| Whether FRED and EIA publish correct prices | Outside our control |

## 3. Test layers

| Layer | Location | What it checks | Test cases |
|---|---|---|---|
| Unit | `tests/unit/` | Calculations and the reading of provider responses. No database or internet. | TC-11, TC-12, TC-15, two extra checks |
| Data quality | Database rules now, dbt tests in Stage 2 | No duplicates, no missing required values | No case of its own. TC-14 covers duplicates. |
| Integration | `tests/integration/` | The loader and the Analytics Service with a real PostgreSQL | TC-13, TC-14, one extra check |
| UI | `tests/ui/` | Each page in Chrome, with Selenium | TC-01, TC-02, TC-04 to TC-10, one extra check |
| End-to-end | `tests/e2e/` | The complete sequence flow, with Selenium | TC-03 |

**Four extra checks** cover small gaps that the 15 cases leave. Their test names contain `extra`.

| Extra check | Layer | Expected |
|---|---|---|
| An instrument without prices | Unit | Its status is `no_data`, and the other four are still returned |
| Returns that do not vary | Unit | No coefficient, with the reason `no_variation` |
| The same instrument chosen twice on Correlation Analysis | UI | `Select two different instruments.` and no results |
| The health address of the app | Integration | It answers 200 with the text `ok` |

**Regression testing** means running all layers again after a change.

**Selenium rules:** find elements by their stable keys, wait for a visible result instead of a fixed time, and save a screenshot when a test fails. A failed test is never retried automatically or skipped to get a green run.

## 4. Test data

- Tests use the database `oil_stock_test`, never real prices or live providers.
- The tests fix "today" as **2025-07-01**, so the results do not depend on the day they are run.
- One command restores the data: `python -m db.seed_test_data`.

| Data | Dates | Purpose |
|---|---|---|
| Part A: Brent and S&P 500 | 33 weekdays, 2024-01-02 to 2024-02-15 | The known answer, `0.60` |
| Gap: no prices | 2024-02-16 to 2025-01-01 | The "not enough data" message |
| Part B: all five instruments | From 2025-01-02 | Latest prices, matrix, rolling correlation, missing dates, outdated WTI |

## 5. Test plan

### Order
Each step starts only when the one before it passes, because a fault in a lower layer makes the results above it unreliable.

| Step | What is run | Command |
|---|---|---|
| 1 | Unit | `python -m pytest tests/unit` |
| 2 | Integration | `python -m pytest tests/integration` |
| 3 | UI | `python -m pytest tests/ui` |
| 4 | End-to-end, three times in a row | `python -m pytest tests/e2e` |
| 5 | Everything, with the HTML report | `python -m pytest` |
| 6 | After each fix: the failed case, then everything | `python -m pytest` |

A last manual check with real FRED and EIA data follows. It also measures speed (NFR-001, NFR-002).

### Environment

| Part | Used |
|---|---|
| Computer | One local computer with Docker and Chrome |
| Language and libraries | Python 3.11, with the fixed versions in `requirements-dev.txt` (Selenium, PyTest, Streamlit, Plotly) |
| Database | PostgreSQL 17 in Docker, port 5434 |
| App under test | Port 8502. A second copy without a database uses port 8503. |
| Internet | Only for installation, the first download of the browser driver, and loading real data |

### Responsibilities

| Role | Does |
|---|---|
| QA Engineer | Writes the strategy, the cases and the Selenium and integration tests. Runs the tests, reports defects and retests them. |
| Data Engineer | Provides the test database and data. Writes the loader and its unit tests. Fixes defects in them. |
| Financial Analyst | Defines the formulas and worked examples. Writes the calculations and their unit tests. Fixes defects in them. |
| Frontend Developer | Builds the pages with the agreed keys and messages. Fixes defects in them. |
| Project Manager | Settles unclear requirements and accepts the final result. |

### Entry and exit criteria

| Selenium testing starts when | Testing is finished when |
|---|---|
| Unit and integration tests pass | All 15 test cases and the four extra checks pass in one full run, and none are skipped |
| The app starts and opens all three pages | TC-03 has passed three times in a row |
| The test data is loaded, and its known answer has been checked | No critical or high defect is open |
| The page keys and messages match `CONTRACTS.md` | Every fixed defect has been retested, and the execution report is written |

### Results
- `tests/reports/report.html`: pass or fail for each test, written by every full run
- `docs/testing/TEST_EXECUTION_REPORT.md`: the final results, with versions and dates
- `docs/testing/defects/`: one file per defect

The last two are written during the final test run.

## 6. Defects

1. The tester writes a file `DEF-001.md`, `DEF-002.md` and so on, with steps, expected result, actual result, evidence, severity and owner.
2. The owner fixes it. The tester does not change product code.
3. The tester repeats the failed case, then the full run.
4. Only the tester closes the defect, after the retest passes.

**Status:** open → fixed → closed. A failed retest sets it back to open. A test that only sometimes fails is also a defect.

| Severity | Meaning | Example |
|---|---|---|
| Critical | The main flow cannot be completed, or a wrong number looks correct | The coefficient shows 0.67 instead of 0.60 |
| High | A required function does not work, with no way around it | The date range is ignored |
| Medium | A function works only in part, or a message is wrong or missing | No reason is given when a coefficient is missing |
| Low | Appearance or wording that does not mislead | A label is cut off |

## 7. Risks

| Risk | Response |
|---|---|
| Streamlit redraws the page, so Selenium loses an element | Find elements again after each action, and wait for the expected text |
| A test changes the data other tests use | Only TC-14 writes data, and it restores the data afterwards |
| Tests run on the real database by mistake | Tests refuse to start if the database name does not end in `_test` |
| A test repeats the app's own mistake | Expected values come from hand-worked examples or the test data, not from the app |
| The internet or a provider fails during the demo | Tests use local data only |
| The app is late, so there is little time for testing | Unit and integration tests run first, and TC-03 is the first Selenium test written |

## 8. Requirements and test cases

| Requirement | What it asks for | Test cases |
|---|---|---|
| FR-005, FR-006 | Check incoming data, handle provider errors | TC-15 |
| FR-010, NFR-005 | No duplicates | TC-14 |
| FR-015 | Read data from PostgreSQL | TC-13 |
| FR-018 | Daily returns | TC-11, TC-12 |
| FR-019 | Align instruments by date | TC-13 |
| FR-024, FR-025 | Market Overview with the latest prices | TC-01 |
| FR-026 | Observation date and collection time | TC-02 |
| FR-028 | Select instruments | TC-03 |
| FR-029 | Select a date range | TC-03, TC-08 |
| FR-030 | Compare prices | TC-03 |
| FR-031 | Correlation | TC-04, TC-11 |
| FR-032, FR-033 | Correlation matrix, rolling correlation | TC-05 |
| FR-034 | Show the period and the number of observations | TC-04 |
| FR-037 | Mark outdated or missing data | TC-09, extra check |
| NFR-014 | Clear error messages | TC-10 |
| TRD 9.4 | Check the user's selections | TC-06, TC-08 |
| D-04 | Negative oil prices | TC-12 |
| UC-001 | View Market Overview | TC-03 |
| UC-002 | Compare prices | TC-03, TC-07 |
| UC-003 | Analyze correlation | TC-05, TC-07 |
| FR-038, FR-039 | Browser tests of the main user flows | TC-01 to TC-10 |
| FR-040 | Test the interfaces to data services | TC-13, TC-15, extra check |
| FR-041 | Test the parts together | TC-13, TC-14 |
| FR-042 | Record pass and fail results | The HTML report and the execution report |

**Stage 1 requirements without a test case of their own:**

| Requirement | How it is checked |
|---|---|
| FR-001, FR-002, FR-004, FR-012, FR-013 | Loading real data twice and counting the rows |
| FR-014, NFR-008, NFR-009, NFR-011 | Review of the database setup, and trying forbidden actions with each database role |
| FR-027, NFR-013, NFR-015 | TC-03 uses the chart and the navigation. Chart labels are checked by eye. |
| NFR-001, NFR-002 | Measured on real data in the final check |
| NFR-003, NFR-004, NFR-006, NFR-007 | Review of the loader, and one run with a wrong key |
| NFR-010, NFR-012, NFR-016 | Review, and a setup from the README by another person |
