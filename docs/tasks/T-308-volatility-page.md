# T-308: Volatility page

- **Status:** todo
- **Owner:** Frontend Developer
- **Stage:** 2a
- **Major component:** yes. Fill in "Proposed implementation" and stop until the user approves it. It may be submitted together with T-309 and T-310 (approval gate A).

## Objective
A Volatility page shows the rolling volatility of daily returns for the selected instruments over a window of 30, 60 or 90, with its details and clear messages when there is too little data.

## Requirements
TRD 7.5 (`int_market_volatility`), D-07, D-27. FR-027, FR-029, FR-034, NFR-013 to NFR-015, TRD 9.3 and 9.4, TRD 11.4. `METRICS.md` volatility section (T-301). `CONTRACTS.md` section 6 (`vol_` keys), as frozen in T-302.

## Dependencies
- Proposal: after T-301 is written.
- Build: T-302, T-305 and T-307 done. Runs after T-307 and before or after T-309 and T-310, never at the same time as them (shared files: `app/main.py`, `app/theme.py`, `app/components.py`).

## Expected deliverables
- `app/volatility.py`, registered in `app/main.py` at `/volatility` with the heading `Volatility`, in the sidebar position given by the contract.

## Acceptance criteria
- [ ] `/volatility` opens with the `h1` text `Volatility`, and the sidebar shows the links in the contract order.
- [ ] Every `vol_` widget and container key of the contract exists. The start values are as in the contract, checked in the browser against the test database.
- [ ] With the T-304 known-answer selection, `vol_latest_{SYMBOL}` and `vol_details_{SYMBOL}` show exactly the expected texts for windows 30, 60 and 90. Changing `vol_window` changes `vol_chart` and the texts. Screenshots for 30 and 90 are in the handoff.
- [ ] Each message case in the contract shows its exact text. Screenshots of each are in the handoff. With the database unavailable (`DB_PORT` pointing at a closed port), `db_error` shows the contract text, with the heading and sidebar but no results.
- [ ] The chart has a title, axis labels with units, the period and one colour per instrument, as on the other pages. The page says that past volatility is not a forecast.
- [ ] `app/volatility.py` has no SQL, no formula and no call to FRED or EIA.
- [ ] **Stage 1 suite:** only the sidebar steps of TC-01 and TC-10 are expected to fail, because there is a new link. T-311 updates them. Any other failure is a defect. The handoff lists the failures.

---

## Proposed implementation
*(Frontend Developer.)* Layout (sketch or screenshot of a mock), which service calls when, how the multiselect and the four texts per instrument are arranged, and risks for Selenium (for example several lines and reruns). Then stop.
**Approved by the user:** no

## Handoff

## QA verification

| Criterion | Result | Command and evidence |
|---|---|---|

**Verdict:**

## Review
