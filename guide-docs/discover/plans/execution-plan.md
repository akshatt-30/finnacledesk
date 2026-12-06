# Execution Plan

## Files to change

### claim_rules.py (modify)
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of the three rules. This is the only application code file that changes in this module.

## Implementation approach

1. **Parse the expense date** from string to `datetime.date` object
2. **Normalize the current claim's vendor** (strip, lowercase, collapse spaces)
3. **Build the duplicate-detection set** from earlier_claims: a set of (normalized_vendor, expense_date) tuples, normalized once
4. **Check FIN-001 (meal limit)**: Look up the grade in rules["meal_limit"], compare amount <= limit, record the check
5. **Check FIN-003 (deadline)**: Calculate (today - expense_date).days, compare <= rules["max_age_days"], record the check
6. **Check FIN-008 (duplicate)**: Check if (normalized_vendor, expense_date) is in the duplicate set, record the check
7. **Determine the decision**: If duplicate → refused/FIN-008; else if late → refused/FIN-003; else if over-limit or no-grade → manager_review/""; else approved/AUTO-001
8. **Return** the dict with decision, decided_by, and the list of three checks

## Tests

The locked tests in `tests/test_module4.py` cover:
- All three rules passing → approved
- Exactly at limit → passes; one rupee over → manager review
- Limit depends on grade; unknown grade → manager review
- 30 days old → passes; 31 days → refused by FIN-003
- Duplicate → refused by FIN-008; same vendor different date → not duplicate
- Duplicate wins over deadline when both fail
- Each check records what was compared

After implementation, run:
1. `uv run pytest tests/test_module4.py`
2. `uv run pytest` (all tests including earlier modules)
3. End-to-end: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`
4. `uv run check.py`

## What I will not do

- Change any other file (claim_decision.py, receipt_reader.py, the locked test file, etc.)
- Add database calls, file I/O, or AI calls to decide_claim()
- Build extra features beyond the three rules (the desk's AUTO-001 guardrails are already in claim_decision.py)
