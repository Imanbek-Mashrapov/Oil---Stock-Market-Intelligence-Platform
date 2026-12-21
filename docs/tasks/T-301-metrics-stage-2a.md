# T-301: Metric definitions for Stage 2a

- **Status:** todo
- **Owner:** Financial Analyst
- **Stage:** 2a
- **Major component:** yes. The new sections of `METRICS.md` are the proposal. The user approves them before T-305 writes code.

## Objective
`METRICS.md` defines every new number that Stage 2a shows (volatility, lead-lag correlation, large-move days, yield changes, the new instruments' units and age limits), with worked examples that tests can check. The open questions D-27, D-29, D-32, D-33, D-34 and D-35 get a proposed answer.

## Requirements
- TRD 7.5 (`int_market_volatility`), D-07, D-27: volatility
- D-29 (scope addition by the user): lead-lag correlation and large-move days. SRS section 10 and `METRICS.md` "How to read": correlation is not causation.
- FR-018, FR-031, FR-034, D-03, D-04: return and correlation rules that the new figures reuse
- FR-037, D-06, D-34: age limits of the new instruments
- FR-035, FR-036, D-28, D-35: run status and last successful update
- D-30, D-31, D-32, D-33: new instruments, their units, calendars and time zones
- `CONTRACTS.md` section 8, items marked **(T-301)**

## Dependencies
- None. This task changes only `docs/METRICS.md`, so it can start before T-300 is done.
- Contracts: fills in every item of `CONTRACTS.md` section 8 marked **(T-301)**. It does not edit `CONTRACTS.md`. Proposed changes go in "Proposed implementation" below.

## Expected deliverables
Updated `docs/METRICS.md`:
1. Header and section 1: Stage 2a scope, the nine instruments and their units, and the display formats for a yield in percent and a change in percentage points (or whatever D-32 settles).
2. Section 6 (matrix): nine instruments and 36 pairs, or fewer if `DGS10` is excluded (D-32).
3. Section 9 (outdated check): the limits for the four new instruments (D-34), with an example for `DTWEXBGS`.
4. **New section: daily change of a yield (D-32).** Weigh the options in D-32 and recommend one. Say which figures use it.
5. **New section: rolling volatility (D-27).** Formula, whether and how it is annualised, window counting (returns or observations, what an excluded return does), minimum, gaps, unit and display, details line.
6. **New section: lead-lag correlation (D-29).** What one lag step is, alignment (D-33), lag 0 to 5, the minimum pairs at each lag, which instruments are "market instruments", and the details line for each cell.
7. **New section: large-move days (D-29).** The threshold rule, which returns are shown (same day, or also later days), the average, and how missing market prices on those days are handled.
8. **New section: pipeline run status (D-35).** When a `running` row is shown as "Incomplete" (the time limit), and what "last successful update" means.
9. "How to read these numbers": Nikkei's time zone and calendar (D-33), a yield is not a price, and the Oil Impact wording (no "cause", "effect" or "prediction"). The exact text proposed for `impact_notice`.
10. Section 10 (rules chosen here): one row for every new rule.

## Acceptance criteria
- [ ] Each new section has a formula, input, missing-value rule, minimum, unit and display format, in the same layout as sections 2 to 9.
- [ ] Each new section has at least one worked example that a reader can recompute by hand, and a boundary table for the minimum (as in section 5, "Boundary cases"): the count just below the minimum gives insufficient data, and the minimum itself gives a value.
- [ ] Lead-lag has an example where the market return at lag `k` equals the oil return, so the expected coefficient is `1.00` at that lag. The test data (T-304) can then build the same pattern as a known answer.
- [ ] D-32 and D-33 each have a recommended option with reasons. D-34 and D-35 are confirmed or changed with reasons. Each is listed under "Proposed implementation" for the user's approval.
- [ ] Every item marked **(T-301)** in `CONTRACTS.md` section 8 has a definition or an exact text: `DGS10` formats, the volatility unit and count rule, the lag step, `threshold`, `impact_notice`, `impact_moves_summary`, `INCOMPLETE_RUN_MINUTES`.
- [ ] Sections 1 to 9 keep every Stage 1 rule and worked example. A diff of `METRICS.md` changes no Stage 1 number. The numbers of the existing sections stay as they are, so that existing references remain valid.
- [ ] No sentence describes a lag or a large-move day as a cause, effect, impact on prices, forecast or signal. `grep -n -i -E "caus|predict|forecast|signal" docs/METRICS.md` shows only sentences that deny these.

---

## Proposed implementation
*(Financial Analyst.)* Summarise the recommended answers to D-27, D-29, D-32, D-33, D-34 and D-35, and any changes suggested to `CONTRACTS.md` section 8. Then stop for the user's approval.
**Approved by the user:** no

## Handoff

## QA verification

| Criterion | Result | Command and evidence |
|---|---|---|

**Verdict:**

## Review
