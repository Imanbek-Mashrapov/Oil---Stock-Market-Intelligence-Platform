# T-307: Existing pages with nine instruments

- **Status:** todo
- **Owner:** Frontend Developer
- **Stage:** 2a
- **Major component:** no. It follows the frozen contract.

## Objective
Market Overview, Price Comparison and Correlation Analysis show all nine instruments, with the right units and formats, and every Stage 1 key, default and message unchanged.

## Requirements
FR-024 to FR-034, FR-037, NFR-001, NFR-013 to NFR-015, D-30 to D-34, ADR-001. `CONTRACTS.md` sections 1 and 6, as frozen in T-302.

## Dependencies
- T-300, T-302, T-304 and T-305 done.
- Run this before T-308 to T-310. All four tasks change `app/main.py`, `app/theme.py` and `app/formatting.py`, so they run one after another, not in parallel.

## Expected deliverables
- `app/market_overview.py`: the `overview_{SYMBOL}_*` containers for nine symbols, in visual groups if the contract allows it, in standard order inside each group.
- `app/formatting.py`: the `DGS10` formats from `METRICS.md` (T-301), and unit tests for them in `tests/unit/` (this also closes the T-008 follow-up "`app/formatting.py` has no unit tests").
- `app/theme.py`: one colour and line style for each new instrument, distinguishable from the five existing ones and colour-blind safe, as the existing palette is.
- `corr_matrix` readable with 9 by 9 cells at 1366 px: every cell value visible as `svg text`, and labels not overlapping.

## Acceptance criteria
- [ ] In the browser against the test database (`APP_TODAY=2025-07-01`): all 45 `overview_{SYMBOL}_*` containers exist with the exact texts of the T-304 table. The handoff has a screenshot of Market Overview.
- [ ] The five Stage 1 instruments show exactly the same texts as before (TC-01, TC-02 and TC-09 expected values for those five).
- [ ] `cmp_start_date` and `cmp_end_date` still start empty. Price Comparison has no widget that is not in the contract. `corr_*` defaults are unchanged. There is no `cmp_range`, `corr_range` or `overview_window` (D-37).
- [ ] `corr_matrix` shows 9 by 9 values (or the size frozen in T-302) at 1366 px. The handoff shows the 81 `svg text` values read with Selenium, and a screenshot.
- [ ] Market Overview loads within 3 seconds with nine instruments (NFR-001). The measured time is in the handoff.
- [ ] `app/` contains no SQL, no metric formula and no call to FRED or EIA.
- [ ] **Stage 1 suite:** every Stage 1 test passes except the ones the contract changes on purpose. The handoff lists them. Expected: TC-01 step 3 (`expect_indicators` counts exactly five) and TC-05 (9 by 9 matrix, failing since T-305). TC-02 and TC-09 still pass, because they check only the five Stage 1 keys; T-311 extends them. Any other failure is a defect.

---

## Proposed implementation
*(Not needed.)*
**Approved by the user:** not needed

## Handoff

## QA verification

| Criterion | Result | Command and evidence |
|---|---|---|

**Verdict:**

## Review
