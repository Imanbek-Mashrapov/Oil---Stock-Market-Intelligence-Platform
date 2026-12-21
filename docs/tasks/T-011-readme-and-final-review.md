# T-011: README and final review

- **Status:** todo
- **Owner:** Project Manager
- **Stage:** 1
- **Major component:** no

## Objective
Another person can set up, run and demonstrate the project without help.

## Requirements
NFR-011, NFR-012, NFR-016, D-00, and "Stage 1 is done when" in `ROADMAP.md`

## Dependencies
T-010.

### Notes from the Stage 1 reviews (2026-12-21)
- The work is not committed. A fresh clone needs a commit first, and the user decides when and how to commit.
- The fresh-clone check is also the first run from a clean commit (T-010) and the first `docker compose up` on an empty volume (T-005). Start from a new clone, or run `docker compose down -v` first.
- The README must say that the tests were run with Chrome only, and that the browser driver must be downloaded once, after which the tests need no internet (T-008, T-009).
- T-001 and T-002 are done. The dependencies are pinned and a fresh install passed `pip check`, but only on Windows with Python 3.11.5. The README must name Python 3.11 and say that other systems were not tried.
- Use `python -m pytest`, not plain `pytest` (T-007 known limits). Ports 5434, 8501, 8502 and 8503 must be free (`CONTRACTS.md` section 7).

## Expected deliverables
- `README.md`: purpose, setup, loading data, starting the app, running the tests, demo steps, known limits
- A final check of `ROADMAP.md`

## Acceptance criteria
- [ ] Someone who did not write the README follows it from a fresh clone and reaches a running app and a passing test run. Their notes are in this file.
- [ ] The README covers where to get the two free API keys, and how to demonstrate the project without internet using the test database.
- [ ] It says that the S&P 500 data may not be republished, so the app runs locally only.
- [ ] It lists Kafka, dbt, Airflow and pipeline monitoring as Stage 2, not as existing features.
- [ ] `git ls-files` lists no key, `.env`, real market data or test report.
- [ ] All five items under "Stage 1 is done when" are checked, each with a link to its evidence.

---

## Proposed implementation
*(Implementer, for major components.)* Approach, files, risks, and changes suggested to the acceptance criteria.
**Approved by the user:** no

## Handoff
*(Implementer.)* What changed, commands run with real output, what was not run, known limits.

## QA verification
*(QA Engineer.)*

| Criterion | Result | Command and evidence |
|---|---|---|

**Verdict:**

## Review
*(Project Manager.)* Verdict and follow-ups.
