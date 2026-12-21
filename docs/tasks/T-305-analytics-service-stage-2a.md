# T-305: Analytics Service for Stage 2a

- **Status:** todo
- **Owner:** Financial Analyst
- **Stage:** 2a
- **Major component:** yes. Fill in "Proposed implementation" and stop until the user approves it (approval gate A).

## Objective
`analytics/` knows the nine instruments and offers the functions that the three new pages call: rolling volatility, lead-lag correlation, large-move days, pipeline status and data freshness. Each is tested against the worked examples of `METRICS.md`.

## Requirements
- FR-015, FR-018, FR-019, FR-031, FR-034, FR-037, D-03, D-04, D-09 (Python calculates every metric)
- FR-035, FR-036, D-28, D-35 (pipeline status)
- D-27, D-29, D-32, D-33, D-34 (as settled in T-301), D-31 and ADR-001 (order)
- `CONTRACTS.md` section 8.5 (proposed), section 5 once T-302 has frozen it

## Dependencies
- Proposal: after T-301 is written (it may be submitted together with T-301).
- Build: T-300, T-301 approved, T-302 done, T-303 done (view exists), T-304 done (known answers for the integration checks).
- Changes the contract: `INSTRUMENTS` (9), the item counts of `get_latest_prices` and `get_correlations`, and the new types and functions.

## Expected deliverables
- `analytics/models.py`: nine `INSTRUMENTS` in the frozen order with the frozen age limits, and the new constants and types.
- `analytics/metrics.py`: the new pure functions.
- `analytics/service.py`: the new functions. They read only `mart.fact_market_prices` and `mart.pipeline_run_history`.
- Unit tests in `tests/unit/` for every new function, from the worked examples of T-301 and their boundary tables. Update your own existing unit tests where the count changes (for example, 15 items become 45), with the reason in a comment that cites D-26 and ADR-001.

## Acceptance criteria
- [ ] Each worked example and each boundary row of the new `METRICS.md` sections has a unit test that names the section. `.venv\Scripts\python.exe -m pytest tests/unit` output is in the handoff.
- [ ] Every new function raises `DatabaseUnavailableError` with exactly `Market data is temporarily unavailable` when the database cannot be reached. One unit test for each function.
- [ ] Too little data is reported in the result, never raised: a unit test for volatility below the window, a lag with too few pairs, and a range with no large-move day.
- [ ] Against the seeded test database (from a Python shell or a short script, output in the handoff): `get_latest_prices` returns 9 items in standard order; `get_correlations` returns the count frozen in T-302; `get_data_freshness` returns 9 items whose statuses match the T-304 table; `get_pipeline_status` shows the seeded runs with the shown statuses from the T-304 table; the volatility, lead-lag and large-move values match the T-304 known answers.
- [ ] `app/` is not touched. `analytics/` has no SQL outside `service.py`, and no call to FRED or EIA.
- [ ] **Stage 1 suite:** every Stage 1 test passes, except the ones this task changes on purpose. The handoff lists them, with the reason. Expected: only the count in `tests/unit/test_service.py` (15 to 45) and the 5 by 5 matrix of TC-05, which T-311 updates. Any other failure is a defect.
- [ ] No Stage 1 function signature, type field or error message changes. `git diff HEAD -- analytics/` shows only additions to Stage 1 types, apart from the four new `INSTRUMENTS` rows.

---

## Proposed implementation
*(Financial Analyst.)* Function list with signatures, data flow (which queries, how alignment and lags are done), how `now` is supplied to `get_pipeline_status` (a new `APP_NOW` setting would change `CONTRACTS.md` section 3), expected query time for 45 matrix cells and for 7 instruments by 6 lags, and risks. Then stop.
**Approved by the user:** no

## Handoff

## QA verification

| Criterion | Result | Command and evidence |
|---|---|---|

**Verdict:**

## Review
