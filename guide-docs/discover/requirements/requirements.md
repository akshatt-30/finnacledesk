# Requirements: decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim should be approved, refused, or sent to a manager, using three financial rules in plain Python. No AI call, no file access, no database, no system clock—everything the function needs arrives as arguments, making it easy to test and impossible to fool.

## Functional requirements

### FR1: Check meal limit by grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. Limits: Grade 1 = ₹1,500, Grade 2 = ₹2,000, Grade 3 = ₹2,500. If the grade is empty or not in the rules dict, the claim goes to manager review (not approved, not refused). A claim exactly at the limit passes.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Check submission deadline (FIN-003)
The expense must be at most 30 calendar days old. Parse the expense_date string (YYYY-MM-DD) to a date object, calculate (today - expense_date).days, and check it's <= max_age_days. 30 days passes, 31 days is refused with decided_by "FIN-003".

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Check for duplicates (FIN-008)
Build a set of (normalized_vendor, date) tuples from earlier_claims once at the start. Normalize vendors by converting to lowercase, stripping leading/trailing spaces, and collapsing multiple spaces to one. Check if the current claim's (normalized vendor, date) is in the set. If yes, refuse with decided_by "FIN-008". Duplicates take precedence over all other failures.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`

### FR4: Return the decision
- **refused** with decided_by "FIN-008" if duplicate, else "FIN-003" if past deadline
- **approved** with decided_by "AUTO-001" only if all three rules pass
- **manager_review** with decided_by "" for anything else (over limit, unknown grade)

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`

### FR5: Record all three checks
Return a list of three check dicts, one per rule, each with: rule_id, name, checked (a string describing what was compared), passed (boolean). All three checks are recorded even if an earlier rule causes refusal.

**Test:** `test_each_check_says_what_was_compared`

## Guardrails

**G1: Pure function**
`decide_claim()` has no side effects. It calls no AI model, reads no files, queries no database, checks no system clock. This makes it fast, deterministic, and easy to test. It also means the decision logic cannot be manipulated by text on a receipt (a model could be fooled by "pre-approved" or "pay now", but code cannot).

**G2: Duplicates always win**
When a claim fails multiple rules, duplicates (FIN-008) take precedence over deadline (FIN-003) and meal limit (FIN-001). This is enforced by checking in order (meal limit, deadline, duplicate) but always returning FIN-008 if it fails, even if earlier rules also failed.

**G3: Conservative approval**
Anything not clearly fine goes to manager_review, never to approved. Examples: amount over the limit, grade empty or not in the rules dict, any unexpected data. Only a claim that passes all three rules is approved.

**G4: Vendor normalization is consistent**
Use the same normalization for the current claim's vendor and all vendors in earlier_claims: `.strip().lower()` then `re.sub(r"\s+", " ", ...)` to collapse spaces. This catches "Cafe Aroma", " CAFE  AROMA ", "cafe aroma" as duplicates.

## How each requirement will be tested

- Run `uv run pytest tests/test_module4.py` (the locked tests)
- Run `uv run pytest` to confirm earlier modules still pass
- Run the end-to-end flow: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`, expecting "Approved automatically (AUTO-001)"
- Run `uv run check.py` to lint and type-check the code
