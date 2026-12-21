# T-004: Test Strategy and Test Cases

- **Status:** done
- **Owner:** QA Engineer
- **Stage:** 1
- **Major component:** no

## Objective
The two written documents the course asks for. The automation in T-009 follows them.

## Requirements
BR-012, FR-038 to FR-042, TRD 11, D-17, D-18

## Dependencies
T-002, T-003. Uses `SEQUENCE_FLOW.md` for the 15 cases and `CONTRACTS.md` section 6 for exact texts.

## Expected deliverables
- `docs/testing/TEST_STRATEGY.md`: scope, the five test layers, environment, test data, entry and exit criteria, risks, defect process
- `docs/testing/TEST_CASES.md`

## Acceptance criteria
- [ ] `TEST_CASES.md` has exactly TC-01 to TC-15, with the same meaning as in `SEQUENCE_FLOW.md`.
- [ ] Each case has an ID, title, type, requirement, preconditions, test data, numbered steps and expected result.
- [ ] Each expected result is an exact text, number or visible state, not "works correctly".
- [ ] TC-03 covers all 16 steps of the sequence flow in order.
- [ ] TC-04 states the expected coefficient `0.60` and 32 paired returns, and where they come from (`METRICS.md` section 5, Example B).
- [ ] The strategy has a table linking requirements to test cases, and lists what is not tested in Stage 1.

---

## Proposed implementation
*(Implementer, for major components.)* Approach, files, risks, and changes suggested to the acceptance criteria.
**Approved by the user:** no

## Handoff
**2026-12-21.** Added `docs/testing/TEST_STRATEGY.md` (the test plan is its section 5) and `docs/testing/TEST_CASES.md`.

**Checked**
- A script compared `TEST_CASES.md` with `SEQUENCE_FLOW.md` and `CONTRACTS.md`: 15 cases, the same titles and order, every field present, steps numbered without gaps (16 in TC-03), and every widget key and page message found in the contract.
- The expected numbers were calculated separately from the formulas in `METRICS.md`: 0.60 with 32 paired returns, the rolling values, the changes +296.76% and -56.61%, and the dates for 29 and 30 paired returns.
- The two queries in TC-01 and TC-13 ran in SQLite on made-up rows, not in PostgreSQL.

**Not run:** all 15 test cases, and the setup commands. The app and the test data do not exist yet.

**Known limits**
- **Exact numbers missing in TC-01, TC-05 and TC-13.** T-005 does not fix the Part B prices or the missing dates, so these cases compare with a query, the data file or a relation between numbers.
- **`-k tc11`, `-k tc12` and `-k tc15` need test names that contain `tc11`, `tc12` and `tc15`.** The tests now in `tests/unit/test_metrics.py` have no case numbers, so the commands in TC-11 and TC-12 select nothing yet.
- **No case covers** `No data available` (FR-037), the two messages for "the returns do not vary" and "same instrument twice", or the Streamlit health check in D-17.
- **TC-15** reads "retry up to 3 times" as 4 requests in total.

## QA verification
*(QA Engineer.)*

**This task belongs to the QA Engineer, so this is a check of my own work.** It was rerun from scratch on 2026-12-21, about 00:20 UTC. I did not rely on the handoff above. The scripts are outside the repository and use no project code.

| Criterion | Result | Command and evidence |
|---|---|---|
| `TEST_CASES.md` has exactly TC-01 to TC-15, with the same meaning as `SEQUENCE_FLOW.md` | Pass | `python -I check_t004.py`: the headings are TC-01 to TC-15 in order, with no extra case, and all 15 titles are identical to the table in `SEQUENCE_FLOW.md`. The requirements per case agree too, for example TC-03 UC-001, UC-002, FR-028 to FR-030. |
| Each case has ID, title, type, requirement, preconditions, test data, numbered steps and expected result | Pass | The same script found `Type`, `Requirements`, `Preconditions`, `Test data` and `Status` in all 15 cases, a "Step / Action / Expected result" table in each, and steps numbered from 1 without gaps (5, 5, 16, 7, 9, 4, 6, 5, 4, 4, 4, 4, 6, 6, 7). |
| Each expected result is an exact text, number or visible state | Pass | A search for "works correctly", "as expected", "correct", "properly" and "appropriate" found nothing. Every message is quoted exactly as in `CONTRACTS.md` section 6. The least exact result is TC-03 step 15, "Brent is near 397 and S&P 500 near 43", which is meant for a check by eye of a chart. The automated test checks 396.76 and 43.39 within 0.01, and TC-13 step 2 gives the exact prices 396.76 and 433.92. |
| TC-03 covers all 16 steps of the sequence flow in order | Pass | TC-03 has steps 1 to 16, and each bold step name is the sequence-flow step with the same number, from "User opens the dashboard" to "App displays the comparison and results". |
| TC-04 states `0.60`, 32 paired returns, and the source (`METRICS.md` section 5, Example B) | Pass | TC-04 "Test data" and "Where the expected values come from": 0.60, 32 paired returns, METRICS section 5 Example B, 4,800 / sqrt(4,000 x 16,000). Recalculated separately: r = 0.6000000000 with n = 32. |
| The strategy has a requirements-to-test-cases table and lists what is not tested in Stage 1 | Pass | `TEST_STRATEGY.md` section 8 (24 rows, plus a table of Stage 1 requirements without a case of their own) and section 2 "Not tested in Stage 1" (8 rows). |

**Expected values checked again from the data file:** `check_t004.py` recalculated these from `db/test_data/market_prices.csv` with plain Python, without the app or `analytics/`, and every value in `TEST_CASES.md` matched:
- TC-01: the five prices and changes, for example `72.08`, `+2.24 (+3.21%)`
- TC-09: the ages, WTI 21 days and Brent 7 days
- TC-05: all 25 matrix values; the pair `-0.27` with n 120, period 2025-01-02 to 2025-06-24 and 7 unmatched; windows 91/61/31 with latest values 0.80/0.22/-0.12; the Part A matrix with 4 values and 21 `n/a`
- TC-07: n 29 and 30
- TC-08: the gap has 0 pairs
- TC-13: 33 and 121 rows, 7 unmatched, 2025-02-17 and 2025-05-05 not included, last row 396.76 and 433.92

**The handoff's known limits now:** the `tc11`, `tc12` and `tc15` names exist (T-007, T-009). The missing coverage of `No data available`, "the returns do not vary" and the health check is now covered by the extra checks of T-009, and the two texts are checked in the browser in T-008.

**Verdict:** pass

## Review
*(Project Manager.)* Reviewed on 2026-12-21.

**Verdict: done.**

**QA checked its own work.** That is weaker than an independent check, so I did not accept the QA table on its own. Three things make up for it:
1. **My own checks of the documents.** `TEST_CASES.md` has exactly the headings TC-01 to TC-15, in order, with the titles of `SEQUENCE_FLOW.md`. TC-03 has 16 numbered step rows. A search for "works correctly", "as expected" and "properly" finds nothing. `TEST_STRATEGY.md` has section 2 (scope, with what is not tested in Stage 1) and section 8 (requirements and test cases). I recalculated TC-04's 0.60 with 32 paired returns from `METRICS.md` section 5, Example B (see the T-003 review).
2. **Other owners depended on these cases and found them consistent.** The T-007 and T-008 checks used the same exact texts and numbers on separate code, and the T-008 messages match `CONTRACTS.md` section 6 word for word.
3. **The cases were executed.** Every case passed in the final full run (`TEST_EXECUTION_REPORT.md`, section 11), and an independent run of the full suite earlier the same day also passed. A case whose expected result was vague or wrong would have shown up there; the deliberate-break table in T-009 shows the tests fail when the product is wrong.

| Criterion | Evidence | Accepted |
|---|---|---|
| 1. Exactly TC-01 to TC-15, same meaning as `SEQUENCE_FLOW.md` | QA script and my heading check | yes |
| 2. Every field present in every case | QA script: all fields in all 15 cases, steps numbered without gaps | yes |
| 3. Exact expected results | No vague wording found. TC-03 step 15 ("near 397" and "near 43") is a check by eye of a chart; the automated test checks 396.76 and 43.39 within 0.01, and TC-13 gives the exact prices. Accepted as a visible state with the exact values next to it. | yes |
| 4. TC-03 covers the 16 steps in order | 16 step rows; the step names match `SEQUENCE_FLOW.md`; `tests/e2e/test_main_flow.py` comments follow the same numbering | yes |
| 5. TC-04: 0.60, 32 and their source | TC-04 cites METRICS section 5 Example B; recalculated | yes |
| 6. Requirements table and "not tested in Stage 1" | `TEST_STRATEGY.md` sections 8 and 2 | yes |

**The handoff's known limits are closed:** the `tc11`, `tc12` and `tc15` names now exist (174 tests collected, each of TC-01 to TC-15 has at least one). `No data available`, "the returns do not vary" and the health endpoint are covered by the four extra checks in T-009 and by the browser checks of T-008, without changing the 15 approved cases.

**Contract drift:** none. Every widget key and message in the cases comes from `CONTRACTS.md` section 6.

**Scope:** in scope. No Stage 2 component is tested; the strategy lists them as not tested.

**Follow-ups (do not block this task):** none.
