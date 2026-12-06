# Module 4 Audit Trail

## Start, 2026-12-06T15:58:22Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read guide-state.md (created it), claim_decision.py, claim_rules.py, test_module4.py, receipt_reader.py, rule_card.csv, claims_store.py, and the module 4 checklist.
**Decision:** Starting Module 4. The function `decide_claim()` in `claim_rules.py` must implement three rules (FIN-001 meal limit by grade, FIN-003 deadline, FIN-008 duplicates) in plain Python with no external dependencies. Next: Requirements stage.

## Requirements, 2026-12-06T16:07:15Z
**Student said:** "answered all questions. Go ahead"
**Done:** Wrote requirement verification questions, received answers (all matched recommendations B, A, B, B, C).
**Decision:** Proceeding to write requirements.md.

## Requirements approval, 2026-12-06T16:10:38Z
**Student said:** "approved"
**Done:** Wrote requirements.md covering the goal, 5 functional requirements (FR1-FR5), 4 guardrails (G1-G4), and test strategy. Verified against checklist: all 4 items PASS.
**Decision:** Requirements approved. Next: Execution plan.

## Execution plan approval, 2026-12-06T16:13:52Z
**Student said:** "approved"
**Done:** Wrote execution-plan.md describing the one file to change (claim_rules.py), the 8-step implementation approach, tests to run, and what will not be done. Verified against checklist: all 2 items PASS.
**Decision:** Execution plan approved. Next: Code generation plan.

## Code generation plan approval, 2026-12-06T16:17:43Z
**Student said:** "approved"
**Done:** Wrote code-generation-plan.md with 14 checkboxed steps covering helper functions, duplicate set construction with vendor normalization, date parsing, three rule checks, decision logic, and verification tests. Verified against checklist: all 3 items PASS.
**Decision:** Code generation plan approved. Next: Code and test run.

## Code and test run, 2026-12-06T16:32:22Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 4: deciding a claim in code"."
**Done:** Implemented decide_claim() with two helper functions (_normalize_vendor, _rupees) and three rule checks. All 11 module 4 tests passed (0.11s). All 43 tests passed (41.48s). End-to-end test with RC-14: approved automatically (AUTO-001). check.py: 8/8 checks passed.
**Decision:** All tests pass. Proceeding to Finish stage: update guide-state.md and audit.md, stage files, check for keys, commit.

## Finish, 2026-12-06T16:32:55Z
**Student said:** (continuing from previous message)
**Done:** Updated guide-state.md and audit.md. Staged 7 files: claim_rules.py and 6 guide-docs files. Key check printed no files (grep exit code 1). Committed with message "Module 4: deciding a claim in code". Working tree clean.
**Decision:** Module 4 complete. The function decide_claim() implements three financial rules (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicates) in pure Python with no AI, files, or database access, making decisions that cannot be manipulated by text printed on receipts.
