# T-300: Stage 1 baseline before Stage 2a

- **Status:** blocked (waits for the user's answers to D-37)
- **Owner:** QA Engineer (baseline run). The restore steps are done by the owner of each file: Data Engineer (`ingestion/models.py`), Financial Analyst (`analytics/models.py`), Frontend Developer (`app/`).
- **Stage:** 2a
- **Major component:** no

## Objective
Stage 2a starts from the reviewed Stage 1 code, with a measured test count, and the submitted state can be found again. Stage 2a is built on `main` without a branch (D-26), so this is the only fixed point to come back to.

## Requirements
D-26, D-37. NFR-012 (repeatable setup). The Stage 1 exit criteria in `ROADMAP.md`.

## Dependencies
- The user's answers to D-37: discard the uncommitted code draft (recommended); commit the Stage 1 documents and add a tag (recommended).
- No other task. Every Stage 2a task that changes code or tests starts only after this one is done.

## Expected deliverables
- If the user chooses D-37 (a): the six code files listed in D-37 restored to `HEAD`, each by its owner (`git restore <file>`). No other file changes.
- After the user's go-ahead: one commit with the uncommitted Stage 1 documents, and the tag, if the user approves it.
- A baseline run recorded below: the full suite on the test database.

## Acceptance criteria
- [ ] `git diff --stat HEAD -- analytics app ingestion db tests` prints nothing. If the user chose (b), the handoff lists each kept change, and the baseline run is made on the code as it is.
- [ ] `git status --short` lists no modified or untracked file under `analytics/`, `app/`, `ingestion/`, `db/` or `tests/`.
- [ ] `.venv\Scripts\python.exe -m pytest` on a freshly seeded test database prints `174 passed`, with 0 failed, 0 skipped and 0 errors. The output line and `tests/reports/report.html` are recorded below.
- [ ] `.venv\Scripts\python.exe -m pytest tests/e2e` passes three times in a row. The three output lines are recorded.
- [ ] If the user approved a commit and a tag: `git log -1 --oneline` and `git tag --list "stage-1*"` show them, and `git ls-files` lists no real S&P 500, NASDAQ, VIX, Dow Jones or Nikkei values (D-23, D-30).

---

## Proposed implementation
*(Not needed: not a major component.)*
**Approved by the user:** not needed

## Handoff
*(Each owner: the files restored and the `git diff --stat` output. QA Engineer: the commands and their real output.)*

## QA verification

| Criterion | Result | Command and evidence |
|---|---|---|

**Verdict:**

## Review
