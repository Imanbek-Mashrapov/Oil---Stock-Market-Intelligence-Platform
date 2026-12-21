# T-003: Metric definitions

- **Status:** done
- **Owner:** Financial Analyst
- **Stage:** 1
- **Major component:** no

## Objective
One document defines every number the app shows, with worked examples the tests can use.

## Requirements
FR-018, FR-019, FR-025, FR-030 to FR-034, FR-037, TRD 10, D-03, D-04, D-06

## Dependencies
None. `CONTRACTS.md` refers to this document for all formulas.

## Expected deliverables
- `docs/METRICS.md`

## Acceptance criteria
- [ ] It defines the daily return, latest change, rebased price, correlation, matrix, rolling correlation, analysis details and outdated check. Each has a formula, missing-value rule, minimum sample, unit and worked example.
- [ ] QA recalculates every worked example without the project's code and gets the same displayed numbers.
- [ ] The minimum of 30 is stated as paired returns, and the boundary table shows 30 shared prices as insufficient and 31 as enough.
- [ ] The names and limits agree with `CONTRACTS.md`, sections 1 and 5.
- [ ] It describes D-04 and D-06 as working defaults, the same as `REQUIREMENTS_REVIEW.md`.

---

## Proposed implementation
*(Implementer, for major components.)* Approach, files, risks, and changes suggested to the acceptance criteria.
**Approved by the user:** no

## Handoff
*(Implementer.)* What changed, commands run with real output, what was not run, known limits.

## QA verification
*(QA Engineer.)*

Checked on 2026-12-21, about 00:20 UTC, on `docs/METRICS.md` as it is on disk. The recalculation used a separate script with plain Python arithmetic (no project code, no pandas), kept outside the repository.

| Criterion | Result | Command and evidence |
|---|---|---|
| Defines daily return, latest change, rebased price, correlation, matrix, rolling correlation, analysis details and outdated check, each with formula, missing-value rule, minimum, unit and worked example | Pass | Read sections 2 to 9. Each has a formula or definition table, a "Missing values" row, a "Minimum" row, a "Unit and display" row and at least one example. Section 8 (analysis details) gives its missing-value rule in the bullets ("If `n = 0` there is no period") and its minimum as "Zero counts are valid", not in rows of their own. |
| QA recalculates every worked example without the project's code and gets the same displayed numbers | Pass | `python -I recalc_metrics.py` (plain Python). Section 2 A: `+2.50%`, `-5.00%`. 2 B: returns none, null, null, `+50.00`, excluded 2; without the rule -124.34, with the price deleted -50.00. Section 3: `-4.10`/`-5.00%`, `+2.00`/`+12.50%`, `-54.98`/`n/a`, `+45.98`/`n/a`. Section 4 A: 100/105/95 and 100/101/102.50, `-5.00%`, `+2.50%`; 4 B: base moves to 2020-04-21, 150.00 and 102.00; 4 C: -205.44, 50.00, 75.00. Section 5 A: x = 10, -10, 20, 0 and y = 30, -10, 10, -30, sums 600/500/2,000, r = `0.60`, n 4, unmatched 1, period 2024-01-10 to 2024-01-17; returns before aligning give `0.67`. 5 B: 33 prices, n 32, sums 4,800/4,000/16,000, r = 0.6000000000. 5 C: S&P returns -1.79%, -1.82%, +2.00%; n 1, excluded 2, period 2020-04-21 to 2020-04-22. Section 6: n 3, 3, 2 and 4. Section 7 A: 1.00, 0.00, gap; 7 B: 3 windows 0.6014, 0.6009, 0.6014. Section 9: ages 5/6/12/13 give Current/Outdated/Current/Outdated. Every displayed number matches. |
| Minimum of 30 stated as paired returns; boundary table shows 30 shared prices insufficient and 31 enough | Pass | "Boundaries at a glance" and section 5 say "Paired returns, after excluded pairs are dropped". The same script rebuilt all five rows of the boundary table: 30 dates n 29 insufficient; 31 n 30 shown; 32 with a negative in the middle n 29; 33 n 30 shown; 32 with a negative on the first or last date n 30 shown. |
| Names and limits agree with `CONTRACTS.md` sections 1 and 5 | Pass | Symbols BRENT, WTI, SP500, NASDAQ, VIX and their units; limits 12 days for oil and 5 for the indices, with "exactly at the limit is still current" in both; minimum 30 (`MIN_PAIRED_RETURNS`); windows 30, 60, 90 (`ROLLING_WINDOWS`); insufficient data for too few pairs and for no variation (`too_few_pairs`, `no_variation`); percent units. Wording differs in one place without a conflict: METRICS section 9 calls an instrument without observations "unavailable", and the contract uses the status `no_data` and the text `No data available`. |
| D-04 and D-06 described as working defaults, as in `REQUIREMENTS_REVIEW.md` | Pass | METRICS section 10, last paragraph: "working defaults for Stage 1 ... not approved individually". `REQUIREMENTS_REVIEW.md` D-04 and D-06: "working default for Stage 1 ... not approved individually". |

**Note for the review:** the Handoff section of this task is empty. The METRICS changes made during T-007 are described in the T-007 handoff. This QA check covers the document as it is now.

**Verdict:** pass

## Review
*(Project Manager.)* Reviewed on 2026-12-21.

**Verdict: done.**

**What I read:** `docs/METRICS.md` as it is on disk (the boundary table, sections 5 and 10, and the closing notes), the QA table above, and the T-007 handoff, which lists the edits to this document made during T-007. I recalculated Example B of section 5 myself: deviations 5, -15, 15, -5 and 30, -10, 10, -30 per cycle, 8 cycles, sums 4,800 / 4,000 / 16,000, r = 4,800 / 8,000 = 0.60 with n = 32. That is the number TC-03, TC-04, T-007 and T-008 rely on.

| Criterion | Evidence | Accepted |
|---|---|---|
| 1. Every metric with formula, missing-value rule, minimum, unit and example | QA read sections 2 to 9. Section 8 gives its missing-value rule and minimum in bullets, not rows, which still states both. | yes |
| 2. Worked examples recalculated without project code | QA's plain-Python script reproduced every displayed number in sections 2 to 9. My own check of Example B agrees. | yes |
| 3. Minimum of 30 as paired returns; 30 shared prices insufficient, 31 enough | Boundary table and section 5. QA rebuilt all five rows of the boundary table. TC-07 (29 and 30) passed in the final run. | yes |
| 4. Names and limits agree with `CONTRACTS.md` sections 1 and 5 | QA compared symbols, units, age limits, `MIN_PAIRED_RETURNS`, `ROLLING_WINDOWS` and the insufficient-data reasons. The one wording difference ("unavailable" here, `no_data` and `No data available` in the contract) describes the same state and is not a conflict. | yes |
| 5. D-04 and D-06 as working defaults | Section 10, last paragraph, matches `REQUIREMENTS_REVIEW.md`. | yes |

**The empty Handoff.** The document was written before T-007, and its later edits (section 10 wording for D-04 and D-06, two sentences in section 8) are recorded in the T-007 handoff. No acceptance criterion depends on the implementer's account: every criterion is about the document as it stands, and QA checked each one independently against it. So the missing handoff is a gap in the record, not missing evidence, and I do not send the task back for it. Rule for the rest of the project: a change to a document is recorded in the handoff of the task that owns that document, with a pointer from the task that caused it.

**Contract drift:** none. `CONTRACTS.md` refers to this document for all formulas and restates none of them differently.

**Scope:** in scope. Volatility (D-07) is not defined here, as Stage 1 requires.

**Follow-ups (do not block this task):** none.
