# Sequence flow and how it is tested

**Status:** approved by the user on 2026-12-21.

**Project idea:** track oil prices and see how they move together with stock markets. The platform shows correlation; it does not prove that oil causes market moves.

## Main flow

```mermaid
sequenceDiagram
    actor User
    participant UI as Streamlit
    participant AS as Analytics Service
    participant DB as PostgreSQL
    participant P as Plotly

    User->>UI: 1. Open dashboard
    UI->>AS: 2. Request market overview
    AS->>DB: 3. Fetch latest prices of all five indicators
    DB-->>AS: 4. Return observations
    AS-->>UI: 5. Return latest prices
    UI-->>User: 6. Display Market Overview
    User->>UI: 7. Select Brent and S&P 500
    User->>UI: 8. Select date range and press Compare
    UI->>AS: 9. Request comparison
    AS->>DB: 10. Fetch aligned observations
    DB-->>AS: 11. Return data
    AS->>AS: 12. Calculate returns and correlation
    AS-->>UI: 13. Return analytics
    UI->>P: 14. Build charts
    P-->>UI: 15. Return figure
    UI-->>User: 16. Display comparison and results
```

### Changes from the original diagram
- **Step 3** fetches all five indicators: Brent, WTI, S&P 500, NASDAQ and VIX. The original listed three.
- **Step 8** includes a Compare button, as SRS UC-002 requires.
- **Steps 15 and 16:** Plotly returns the figure to Streamlit, and Streamlit shows it to the user.

"Analytics Service" is a Python module inside the app, not a separate server. The BRD excludes a separate backend.

## Which test covers which step
Selenium sees only what the user sees, so it tests the steps that touch the User. Lower-level tests cover the rest.

| Steps | What happens | Test level | Test cases |
|---|---|---|---|
| 1, 6 | The user opens the app and sees prices | Selenium | TC-01, TC-02 |
| 2 to 5 | The service reads the latest prices | Integration | TC-13 |
| 7, 8 | The user makes a selection | Selenium | TC-03, TC-06, TC-08 |
| 9 to 11 | The service reads aligned data | Integration | TC-13 |
| 12 | Returns and correlation are calculated | Unit | TC-11, TC-12 |
| 13 to 16 | The chart and result appear | Selenium | TC-03, TC-04 |
| 1 to 16 | The complete flow | End-to-end, Selenium | **TC-03** |

**TC-04 ties the layers together.** The test database holds fixed prices whose correlation is calculated separately in advance. Selenium reads the number on the page and compares it with that value. If the database, the calculation or the page is wrong, the test fails.

## Test cases

| ID | Test case | Type | Requirements |
|---|---|---|---|
| TC-01 | Market Overview opens and shows all five indicators | Selenium | FR-024, FR-025 |
| TC-02 | Each indicator shows its observation date and collection time | Selenium | FR-026 |
| **TC-03** | **Complete main flow, steps 1 to 16** | Selenium | UC-001, UC-002, FR-028 to FR-030 |
| TC-04 | The displayed correlation and number of observations match the known values | Selenium | FR-031, FR-034 |
| TC-05 | Correlation Analysis shows the matrix, and changing the window updates the rolling chart | Selenium | FR-032, FR-033, UC-003 |
| TC-06 | Only one instrument selected: the app asks for two | Selenium, negative | TRD 9.4 |
| TC-07 | Fewer than 30 paired returns: a warning appears instead of a number | Selenium, negative | UC-002, UC-003 |
| TC-08 | Incomplete or empty date range: a clear message, no crash | Selenium, negative | FR-029, TRD 9.4 |
| TC-09 | Old data is marked as outdated | Selenium | FR-037 |
| TC-10 | Database unavailable: a clear message without technical details | Selenium, negative | NFR-014 |
| TC-11 | Returns and correlation match worked examples | Unit | FR-018, FR-031 |
| TC-12 | A negative oil price produces no return and is counted as excluded | Unit | D-04 |
| TC-13 | The service returns the right rows from PostgreSQL, aligned by date | Integration | FR-015, FR-019 |
| TC-14 | Loading the same data twice creates no duplicates | Integration | FR-010, NFR-005 |
| TC-15 | Missing FRED values and API errors are handled | Unit | FR-005, FR-006 |

## How it connects to the course requirements

| Required | Where it is |
|---|---|
| UI | Streamlit: Market Overview, Price Comparison, Correlation Analysis |
| Test strategy | `docs/testing/TEST_STRATEGY.md` (to be written from this document) |
| Test cases | `docs/testing/TEST_CASES.md` (the 15 cases above, with steps and expected results) |
| Automation of the sequence flow | `tests/e2e/` for TC-03, `tests/ui/` for the other Selenium cases |
