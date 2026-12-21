# T-302: Freeze the Stage 2a contracts and update the sequence flow

- **Status:** todo
- **Owner:** Project Manager
- **Stage:** 2a
- **Major component:** no. The changes to `SEQUENCE_FLOW.md` need the user's approval, because the user approved that document.

## Objective
Move the approved parts of `CONTRACTS.md` section 8 into sections 1 to 7, so that every implementer and the QA Engineer build against one fixed interface. Update `SEQUENCE_FLOW.md` from five indicators to nine, and add how the new pages are tested.

## Requirements
D-26 to D-37, ADR-001. FR-022, FR-035 to FR-037, TRD 9.2 (page 4), TRD 11.4 (stable keys).

## Dependencies
- T-301 approved by the user.
- The proposals of T-303, T-305, T-308, T-309 and T-310 approved by the user (approval gate A, `ROADMAP.md`).
- The user's answers to D-31 (order), D-30 question 1, D-35 and D-36.

## Expected deliverables
- `docs/CONTRACTS.md`: sections 1 to 7 updated, section 8 removed or reduced to what is still open, and one row in the Changes table for each Stage 1 entry that changes, with who is affected and the migration.
- `docs/SEQUENCE_FLOW.md`: step 3 says "all nine indicators". "Changes from the original diagram" and the test-case table are updated, and the cases from T-306's plan (TC-16 onward) are listed. If the user wants the new pages in the flow, add a second diagram for them. TC-03 stays the main flow.
- ADR-001 set to "accepted" or "superseded".

## Acceptance criteria
- [ ] `grep -n "Proposed for Stage 2a" docs/CONTRACTS.md` finds nothing, or only a short list of items still open, each with an owner.
- [ ] Every key, function, type, page path and message text named in T-305, T-307, T-308, T-309 and T-310 appears in `CONTRACTS.md` sections 1 to 7, and no item is still marked **(T-301)**.
- [ ] The Changes table has one row each for: `INSTRUMENTS` (5 to 9), `get_latest_prices` (9 items), `get_correlations` (45 items, or the number D-32 gives), `corr_matrix` (nine instruments), the sidebar links, the `percent` unit, `mart.pipeline_run_history` and the `oil_app` right, and each new page.
- [ ] `grep -n -i "five" docs/SEQUENCE_FLOW.md docs/CONTRACTS.md` shows no sentence that still describes the instrument set as five.
- [ ] The user's approval of the `SEQUENCE_FLOW.md` change is recorded with its date, in its status line and below.
- [ ] The QA Engineer checks the frozen contract against the approved proposals and records any difference below.

---

## Proposed implementation
*(Not needed.)*
**Approved by the user:** not needed for `CONTRACTS.md`. For `SEQUENCE_FLOW.md`: no

## Handoff

## QA verification

| Criterion | Result | Command and evidence |
|---|---|---|

**Verdict:**

## Review
