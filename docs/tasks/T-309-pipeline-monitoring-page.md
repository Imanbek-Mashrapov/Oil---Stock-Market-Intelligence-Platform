# T-309: Data Pipeline Monitoring page

- **Status:** todo
- **Owner:** Frontend Developer
- **Stage:** 2a
- **Major component:** yes. Fill in "Proposed implementation" and stop until the user approves it. It may be submitted together with T-308 and T-310 (approval gate A).

## Objective
An administrator sees the latest loader run, the last successful update, recent runs with their errors, and the freshness of each instrument, without Kafka or Airflow (D-28). This replaces T-204 of the earlier Stage 2 plan.

## Requirements
FR-022, FR-035, FR-036, FR-037, UC-004 (read as in D-28), TRD 9.2 page 4 (last execution, status, latest observation, data source, freshness, failed or incomplete updates), TRD 11 ("Open Pipeline Monitoring. Verify that pipeline information is displayed."), NFR-014, D-28, D-35. `CONTRACTS.md` section 6 (`mon_` keys), as frozen in T-302.

## Dependencies
- Proposal: after T-301 is written.
- Build: T-302, T-303 (view), T-304 (seeded runs), T-305 and T-307 done. Not in parallel with T-308 or T-310 (shared files).

## Expected deliverables
- `app/pipeline_monitoring.py`, registered in `app/main.py` at `/pipeline_monitoring` with the heading `Data Pipeline Monitoring`, last in the sidebar.

## Acceptance criteria
- [ ] `/pipeline_monitoring` opens with the `h1` text `Data Pipeline Monitoring`.
- [ ] Against the seeded test database at the fixed time: `mon_latest_status`, `mon_latest_started_at`, `mon_latest_finished_at`, `mon_latest_rows`, `mon_latest_error` and `mon_last_success` show exactly the texts of the T-304 table. The seeded old `running` row is shown as `Incomplete` (D-35). Screenshot in the handoff.
- [ ] `mon_runs` lists the seeded runs newest first as a static table, and its text can be read with Selenium (no `st.dataframe`).
- [ ] For each of the nine instruments, `mon_freshness_{SYMBOL}_source`, `_observation_date`, `_collected_at` and `_status` show the T-304 values. Each status text equals the one on Market Overview.
- [ ] With an empty `meta.pipeline_runs` (a temporary test database or a stand-in for the service result, described in the handoff), `mon_message` shows `No loader runs recorded yet.` and the freshness part still shows.
- [ ] With the database unavailable, `db_error` shows the contract text, and nothing technical such as a host, port or exception name.
- [ ] The page does not change any data. The app role still has only `SELECT` rights (checked in T-303).
- [ ] **Stage 1 suite:** only the sidebar steps of TC-01 and TC-10 are expected to fail. Any other failure is a defect.

---

## Proposed implementation
*(Frontend Developer.)* Layout, how the error message of a failed run is shown (it may name symbols and provider status codes, never a key), the number of recent runs shown, and risks. Then stop.
**Approved by the user:** no

## Handoff

## QA verification

| Criterion | Result | Command and evidence |
|---|---|---|

**Verdict:**

## Review
