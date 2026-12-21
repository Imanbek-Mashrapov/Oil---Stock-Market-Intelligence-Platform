# T-306: Test strategy and test cases for Stage 2a

- **Status:** todo
- **Owner:** QA Engineer
- **Stage:** 2a
- **Major component:** no

## Objective
The test strategy covers Stage 2a. The test cases cover the three new pages, the four new instruments and the changed Stage 1 cases, each linked to a requirement or decision, with expected values taken from the test data and not from the app.

## Requirements
- BRD 7.1 E (10 to 20 test cases), D-36
- FR-022, FR-035 to FR-037, FR-038 to FR-042, TRD 11 (Selenium flow, including "Open Pipeline Monitoring"), UC-004
- D-26 to D-35, ADR-001, `METRICS.md` (T-301), `CONTRACTS.md` (T-302)

## Dependencies
- T-301 approved and T-302 done. The structure of the cases can be written then.
- T-304 done, before the expected values are filled in.
- The user's answer to D-36 (how many cases).

## Expected deliverables
- `docs/testing/TEST_STRATEGY.md`: product and scope for Stage 2a (pipeline monitoring and volatility are now tested; Kafka, dbt, Airflow and Dubai are still not), test data Parts A, B and C (if T-304 adds one) and the seeded runs, the extra checks (the "other four" instruments become "other eight"), entry and exit criteria, risks, and the requirement table (FR-035, FR-036, and D-27 to D-35).
- `docs/testing/TEST_CASES.md`:
  - **Changed Stage 1 cases, each with a "Changed in Stage 2a" note giving the reason and the decision:** TC-01 (sidebar of six pages, nine indicators), TC-02 (nine dates and collection times), TC-05 (9 by 9 matrix in steps 2 and 8), TC-09 (status of the new instruments), TC-10 (sidebar, and `db_error` on the new pages if D-36 (a) puts it there). Under D-36 (a): TC-11, TC-13 and TC-15 get new steps for the new calculations, reads and series. Their existing steps stay unchanged.
  - **New cases from TC-16.** Under D-36 (a), five cases. Suggested: TC-16 new instruments on Market Overview (units, `DGS10` format, age limits); TC-17 Volatility (known value, window change, insufficient data); TC-18 Data Pipeline Monitoring (latest run, last success, failed and incomplete runs, freshness per instrument); TC-19 Oil Impact (lead-lag known values, large-move days, `impact_notice`, a cell with `n/a`); TC-20 the Stage 2a flow from start to end in one browser session, if the user adds it to `SEQUENCE_FLOW.md` (T-302).
- `docs/SEQUENCE_FLOW.md` is not edited here. T-302 owns it. Send any change needed to the Project Manager.

## Acceptance criteria
- [ ] The total number of cases matches the user's answer to D-36. Under (a), `grep -c "^## TC-" docs/testing/TEST_CASES.md` prints `20`.
- [ ] Every new case and every new step names its requirement or decision. Every expected text matches `CONTRACTS.md` exactly, and every number can be traced to the T-304 known-answer table or a `METRICS.md` example.
- [ ] Every changed Stage 1 case has a dated note: what changed, why, and which decision. No Stage 1 expected value for BRENT, WTI, SP500, NASDAQ or VIX changes. If one must change, the note gives the reason and the Project Manager agrees first.
- [ ] TC-03 (the main flow) has no changed step.
- [ ] The requirement table in `TEST_STRATEGY.md` lists FR-035 and FR-036 with a case, and shows each Stage 2 part that is still not built (Kafka, dbt, Airflow, Dubai) as not tested, with the reason.
- [ ] Another person can follow each new case by hand from "Setup T", without reading the code. Check one new case by hand and record the result below.

---

## Proposed implementation
*(Not needed.)*
**Approved by the user:** not needed

## Handoff

## QA verification
*(The Project Manager checks this task, because the QA Engineer wrote it.)*

| Criterion | Result | Command and evidence |
|---|---|---|

**Verdict:**

## Review
