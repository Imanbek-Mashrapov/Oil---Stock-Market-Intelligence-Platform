# T-313: README, project structure and Stage 2a review

- **Status:** todo
- **Owner:** Project Manager
- **Stage:** 2a
- **Major component:** no

## Objective
The README describes the six pages, the nine instruments, their sources and licences, and the project structure with a diagram, so that another person can run Stage 2a and the tests. Stage 2a is reviewed and closed.

## Requirements
NFR-012, NFR-016, D-24, D-30 (citation of Nikkei Inc. and the Federal Reserve Board), D-26.

## Dependencies
T-312 done.

## Expected deliverables
- `README.md`: pages, instruments, data licence (S&P Dow Jones Indices for `DJIA`; Nikkei Inc. for `NIKKEI225`, with its redistribution terms; the Federal Reserve Board for `DGS10` and `DTWEXBGS`), a short project structure, and one diagram (Mermaid) from the providers to the pages and tests. No mention of how the work was organised internally.
- `docs/ROADMAP.md`: Stage 2a closed, follow-ups listed.

## Acceptance criteria
- [ ] The README lists all six pages and nine instruments with their sources. Its structure section matches `git ls-files` for the folders it names.
- [ ] The licence section cites each source as D-30 requires and states what is not in Git. The wording is checked against D-23, D-24, D-25 and D-30.
- [ ] The Mermaid diagram renders on GitHub (checked on the pushed commit or in a Mermaid preview) and shows no Kafka, dbt or Airflow, which are not built.
- [ ] The QA Engineer follows the README from a fresh clone to a running app with the six pages and a passing `python -m pytest`, using only the README. The result is recorded below.
- [ ] Every link in `README.md` and `docs/ROADMAP.md` resolves.

---

## Proposed implementation
*(Not needed.)*
**Approved by the user:** not needed

## Handoff

## QA verification

| Criterion | Result | Command and evidence |
|---|---|---|

**Verdict:**

## Review
