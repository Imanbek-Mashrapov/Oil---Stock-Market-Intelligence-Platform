# T-304: Fixed test data for Stage 2a

- **Status:** todo
- **Owner:** Data Engineer
- **Stage:** 2a
- **Major component:** no

## Objective
The test database also holds made-up prices for the four new instruments, known answers for volatility, lead-lag and large-move days, and fixed loader runs for the monitoring page. Every Stage 1 row stays exactly as it is, so that the Stage 1 expected values remain true.

## Requirements
- `TEST_STRATEGY.md` section 4 (fixed test data, "today" is 2025-07-01)
- `METRICS.md` new worked examples (T-301), D-29, D-32, D-34, D-35
- `CONTRACTS.md` sections 2 and 3 once frozen (T-302), `db.seed_test_data` and the `_test` rule

## Dependencies
- T-301 approved (the known answers follow its worked examples). T-302 done. T-303 done (the `meta.pipeline_runs` seed needs migration `0002` to be applied first).

## Expected deliverables
- `db/test_data/generate.py` and `db/test_data/market_prices.csv`: rows for `DJIA`, `NIKKEI225`, `DGS10` and `DTWEXBGS`, all made up.
- If T-301 needs it, a new part of the data (Part C) with known answers for lead-lag (for example a market return at lag `k` equal to the oil return) and for large-move days. It must use dates that no Stage 1 case reads, or symbols that no Stage 1 case selects.
- Latest dates that let TC-09 and TC-16 test the new age limits. For example, `DTWEXBGS` 10 days old on 2025-07-01 is still current (limit 12).
- Fixed rows in `meta.pipeline_runs`, loaded by `db.seed_test_data`: at least one `success`, one `failed` with an error message that names a symbol, and one `running` row older than `INCOMPLETE_RUN_MINUTES` before the fixed time.
- A table in the handoff, worked out separately from the app (a script or by hand), with the known answers that T-306 uses.

## Acceptance criteria
- [ ] **Stage 1 rows unchanged:** every row of `market_prices.csv` at `HEAD` is still in the new file, byte for byte. `git diff HEAD -- db/test_data/market_prices.csv` shows only added lines. Because `part_b()` draws all five series from one `rng.standard_normal((5, steps))` call, the new series must come from a separate draw or generator, so that the existing values do not move.
- [ ] Running `.venv\Scripts\python.exe -m db.test_data.generate` twice gives the same file. `git diff --stat` after the second run shows no further change.
- [ ] `.venv\Scripts\python.exe -m db.seed_test_data` prints the new row count, and refuses to run when the database name does not end in `_test`.
- [ ] The file has no real market values. The values are visibly made up (for example, round starting levels as in Part B), and the handoff says how they were made.
- [ ] The known-answer table covers: one volatility value for each window, one lead-lag cell equal to `1.00` (or the value T-301 gives) and one with insufficient data, the number of large-move days and one average, the age and status of each new instrument on 2025-07-01, and the shown status of each seeded run.
- [ ] The full suite still passes against the new data: `.venv\Scripts\python.exe -m pytest` shows the same count as before this task, with 0 failed, 0 skipped. No Stage 1 test is changed in this task.

---

## Proposed implementation
*(Not needed: not a major component. The data design follows T-301.)*
**Approved by the user:** not needed

## Handoff

## QA verification

| Criterion | Result | Command and evidence |
|---|---|---|

**Verdict:**

## Review
