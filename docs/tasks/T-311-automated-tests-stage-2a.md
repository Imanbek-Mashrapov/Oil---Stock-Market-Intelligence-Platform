# T-311: Automated tests for Stage 2a

- **Status:** todo
- **Owner:** QA Engineer
- **Stage:** 2a
- **Major component:** no

## Objective
The Selenium, integration and unit tests cover every new and changed test case from T-306, and the full suite is green again. The Stage 1 tests keep testing what they tested before.

## Requirements
FR-038 to FR-042, TRD 11, `TEST_STRATEGY.md` section 3 (Selenium rules: stable keys, explicit waits, screenshot on failure, no retry or skip), D-26, D-36, ADR-001. `TEST_CASES.md` (T-306), `CONTRACTS.md` (T-302).

## Dependencies
- T-306 done. T-303, T-304, T-305 and T-307 to T-310 done and passed QA.
- Can start for one page as soon as that page has passed QA. It is finished only when all of them are covered.

## Expected deliverables
- **Changed Stage 1 tests,** limited to what the contract changed: the sidebar list in TC-01 and TC-10, nine indicators in TC-01 step 3, nine collection times in TC-02, the new statuses in TC-09, the 9 by 9 matrices and `NAMES` in TC-05. Every change has a comment with the reason and the decision (D-26, ADR-001).
- **New tests** for TC-16 onward, in `tests/ui/` (one file per new page), `tests/e2e/` (TC-20, if planned), and new steps for TC-11, TC-13 and TC-15 in `tests/unit/` and `tests/integration/` (D-36).
- `tests/pages.py`: helpers for the new pages, following the Selenium notes in `CONTRACTS.md` section 6.

## Acceptance criteria
- [ ] **Changed Stage 1 tests:** the handoff has a table of every changed Stage 1 test function: the line or value before, after, and why. `git diff HEAD -- tests/` shows no removed assertion for BRENT, WTI, SP500, NASDAQ or VIX values, and no Stage 1 test removed, skipped or marked `xfail`.
- [ ] `tests/e2e/test_main_flow.py` (TC-03) is unchanged, or each change is only the instrument list or the sidebar list, with a reason.
- [ ] Each new case from TC-16 has a test whose name contains its ID (`test_tc16_...`). `.venv\Scripts\python.exe -m pytest --collect-only -q` lists them all, and the handoff shows that list.
- [ ] Expected values in the new tests come from `TEST_CASES.md` and the T-304 known-answer table, never from running the app.
- [ ] `.venv\Scripts\python.exe -m pytest` passes in full: 0 failed, 0 skipped, 0 errors, no warnings. The count is the T-300 baseline (174) plus the new tests. The output line and `tests/reports/report.html` are in the handoff.
- [ ] Each new Selenium test fails when its expected text is changed on purpose (one temporary change per new test file, reverted, results recorded). This shows the test can fail.
- [ ] No fixed `time.sleep` in a test. Waiting is on a condition, as in `TEST_STRATEGY.md`.

---

## Proposed implementation
*(Not needed.)*
**Approved by the user:** not needed

## Handoff

## QA verification
*(The Project Manager reviews the evidence, because the QA Engineer wrote the tests.)*

| Criterion | Result | Command and evidence |
|---|---|---|

**Verdict:**

## Review
