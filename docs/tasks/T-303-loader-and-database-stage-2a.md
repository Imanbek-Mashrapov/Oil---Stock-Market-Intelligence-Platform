# T-303: Four new instruments in the loader, and the database view for monitoring

- **Status:** todo
- **Owner:** Data Engineer
- **Stage:** 2a
- **Major component:** yes. Fill in "Proposed implementation" and stop until the user approves it (approval gate A).

## Objective
`python -m ingestion.load` also loads Dow Jones, Nikkei 225, the US 10-year Treasury yield and the US dollar index from FRED. The app can read the loader runs through a `mart` view, without any right in `meta`.

## Requirements
- FR-001, FR-002, FR-004 to FR-006, FR-010, FR-012, FR-013, NFR-003 to NFR-005, NFR-009, NFR-011
- FR-022, FR-035, FR-036 (run history read by the monitoring page), D-28
- D-01, D-05, D-13, D-16, D-21 (one provider per symbol), D-30, D-31, ADR-001
- `CONTRACTS.md` section 8.1, 8.2 and 8.4 (proposed), sections 1 to 4 once T-302 has frozen them

## Dependencies
- Proposal: can be written now.
- Build: T-300 done (baseline), T-302 done (frozen contract).
- Changes the contract: `SERIES` (four symbols), the `percent` unit, migration `0002`, view `mart.pipeline_run_history`, the `oil_app` right.

## Expected deliverables
- `ingestion/models.py`: four new `SERIES` entries with the symbols, units and currency of the frozen contract. Nothing else in it changes.
- `db/migrations/0002_pipeline_run_history.sql`: the view and the `SELECT` grant for `oil_app`. `0001` is not edited.
- Unit tests in `tests/unit/` for the new series: the request asks for the right FRED series ID, `"."` is skipped for `DGS10`, and unit and currency are stored as in the contract. Use made-up values in any recorded response. No real `DJIA` or `NIKKEI225` values (D-30).
- A real load into `oil_stock`, with counts recorded in the handoff (counts only, no index values).

## Acceptance criteria
- [ ] `.venv\Scripts\python.exe -m db.setup` applies `0002` on both databases, and a second run changes nothing. Output of both runs is in the handoff.
- [ ] As `oil_app`, `SELECT count(*) FROM mart.pipeline_run_history` works, and `SELECT 1 FROM meta.pipeline_runs` fails with a permission error. As `oil_app`, `meta.schema_migrations` is still not readable.
- [ ] `git diff HEAD -- db/migrations/0001_initial_schema.sql` prints nothing.
- [ ] `.venv\Scripts\python.exe -m ingestion.load` on `oil_stock` ends with exit code 0 and a `success` row. The handoff has, for each of the nine symbols: row count, first and last date, and `count(*) = count(DISTINCT observation_date)`. No price values for `SP500`, `NASDAQ`, `VIX`, `DJIA` or `NIKKEI225`.
- [ ] Running the loader a second time inserts no row for any symbol older than the 30-day lookback (D-13). Output of both runs.
- [ ] The new unit tests pass. `.venv\Scripts\python.exe -m pytest tests/unit/test_loader.py` output is in the handoff.
- [ ] The full suite still passes: `.venv\Scripts\python.exe -m pytest` shows the T-300 baseline count plus the new tests, with 0 failed, 0 skipped and 0 errors. No existing test is changed.
- [ ] `git ls-files` lists no file with real `DJIA` or `NIKKEI225` values. Real `DGS10` or `DTWEXBGS` values only if the user allowed it (D-30, question 1).

---

## Proposed implementation
*(Data Engineer.)* The `SERIES` entries, the migration SQL, how the seed of `meta.pipeline_runs` fits with T-304, the expected loading time for nine symbols, and risks (for example FRED's 10-year window for `DJIA`, D-30). Then stop.
**Approved by the user:** no

## Handoff

## QA verification

| Criterion | Result | Command and evidence |
|---|---|---|

**Verdict:**

## Review
