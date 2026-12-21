# T-310: Oil Impact page

- **Status:** todo
- **Owner:** Frontend Developer
- **Stage:** 2a
- **Major component:** yes. Fill in "Proposed implementation" and stop until the user approves it. It may be submitted together with T-308 and T-309 (approval gate A).

## Objective
A page shows how the market instruments' returns 0 to 5 trading days later moved together with Brent or WTI returns, and how the instruments moved on days of large oil moves. It states plainly that this is correlation, not causation.

## Requirements
D-29 (scope addition decided by the user, not in the specs), D-32, D-33. FR-029, FR-031 and FR-034 (rules reused), SRS section 10 (correlation does not establish causation, no investment recommendations), BRD 7.2 (no forecasting). `METRICS.md` lead-lag and large-move sections (T-301). `CONTRACTS.md` section 6 (`impact_` keys), as frozen in T-302.

## Dependencies
- Proposal: after T-301 is written.
- Build: T-302, T-304 (known answers), T-305 and T-307 done. Not in parallel with T-308 or T-309 (shared files).

## Expected deliverables
- `app/oil_impact.py`, registered in `app/main.py` at `/oil_impact` with the heading `Oil Impact`.

## Acceptance criteria
- [ ] `/oil_impact` opens with the `h1` text `Oil Impact`. `impact_notice` shows the exact text of the contract when the page opens, also when `impact_message` is shown.
- [ ] With the T-304 known-answer selection, `impact_leadlag_chart` shows a value as `svg text` in every cell, or `n/a`. The cell given in the T-304 table shows its expected value, and the cell with too few pairs shows `n/a`. The handoff shows all cell values read with Selenium.
- [ ] `impact_leadlag_{SYMBOL}_{LAG}_details` shows the details line of the contract for the cells in the T-304 table. Pointing at a cell shows the names, the lag, the value and the details.
- [ ] `impact_moves_summary`, `impact_moves_table` and `impact_moves_average_{SYMBOL}` show the T-304 values. A range with no large move shows `impact_moves_message` with its exact text.
- [ ] Switching `impact_oil` from Brent to WTI changes the chart and the large-move results. Reversed dates show the contract message.
- [ ] No text on the page says "cause", "causes", "drives", "predicts", "forecast" or "signal", except in the notice that denies them. Checked with Selenium on the page text and recorded in the handoff.
- [ ] With the database unavailable, `db_error` shows the contract text.
- [ ] `app/oil_impact.py` has no SQL, no formula and no call to FRED or EIA.
- [ ] **Stage 1 suite:** only the sidebar steps of TC-01 and TC-10 are expected to fail. Any other failure is a defect.

---

## Proposed implementation
*(Frontend Developer.)* Layout, how the lag heatmap and the large-move table are arranged, how the notice is placed so that it is seen first, and risks (heatmap reading with up to 7 by 6 cells). Then stop.
**Approved by the user:** no

## Handoff

## QA verification

| Criterion | Result | Command and evidence |
|---|---|---|

**Verdict:**

## Review
