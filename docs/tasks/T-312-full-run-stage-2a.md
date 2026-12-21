# T-312: Full run, report and defects for Stage 2a

- **Status:** todo
- **Owner:** QA Engineer
- **Stage:** 2a
- **Major component:** no

## Objective
One recorded full run of the whole suite on the final Stage 2a code, a manual check with real data for the new pages and instruments, and every defect fixed and retested. This is the evidence that Stage 2a works and that the submission still works.

## Requirements
FR-042, NFR-001, NFR-002, `TEST_STRATEGY.md` sections 5 and 6, D-23, D-25, D-30.

## Dependencies
T-311 done. Real data loaded by T-303.

## Expected deliverables
- `docs/testing/TEST_EXECUTION_REPORT.md`: a new Stage 2a section with versions, dates, counts, and the TC-03 repeat.
- A manual check on `oil_stock` (real data) of the three new pages and the nine instruments, recorded as text. No real Dow Jones, Nikkei, S&P 500, NASDAQ or VIX values in the report. Calculated figures only as far as D-25 and the user's answer to D-30 question 2 allow.
- `docs/testing/defects/DEF-006.md` onward for every defect found, each retested and closed.

## Acceptance criteria
- [ ] `.venv\Scripts\python.exe -m pytest` on the final code: 0 failed, 0 skipped, 0 errors, no warnings. The count equals T-311's count, and the output line is in the report.
- [ ] `.venv\Scripts\python.exe -m pytest tests/e2e` passes three times in a row (TC-03, and TC-20 if planned).
- [ ] Each of the 20 cases (or the number from D-36) has a pass or fail result in the report, with its test name.
- [ ] Real data: each new page opens and shows results on `oil_stock`. Market Overview loads within 3 seconds and each analysis page within the NFR-002 limit, with the measured times recorded.
- [ ] No critical or high defect is open. Every fixed defect has a retest result and the full run was repeated after the last fix.
- [ ] `git ls-files` and `git grep` find no real `DJIA` or `NIKKEI225` values or screenshots in the files this task adds. Screenshots with real index values are kept locally and listed in `.gitignore` (ask the Data Engineer to add new names).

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
