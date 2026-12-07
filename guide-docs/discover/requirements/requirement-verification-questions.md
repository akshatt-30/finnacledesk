# Requirement Verification Questions: Module 6

## Question 1: Case structure
Which existing receipt case form should the new cases follow most closely?

**Options:**
- A. `receipt-duplicate` (simple decision + rule check)
- B. `receipt-just-in-time` (decision + rule + passed check) **[Recommended]**
- C. `receipt-over-limit` (decision + failed check)
- D. Other (please describe)

**Why recommended:** `receipt-just-in-time` shows the full structure for an approval case with a rule check, which matches `receipt-normal`'s needs. `receipt-duplicate` is simpler but doesn't show the `passed` field that `receipt-just-in-time` uses.

[Answer]: B

## Question 2: Confirm field value
What exact value should the `confirm` field hold for both cases?

**Options:**
- A. `"yes"` (lowercase, as given in the task)
- B. `"yes, file it"` (the full phrase some cases use)
- C. Either is acceptable
- D. Other (please describe)

**Why recommended:** The task says "confirmed 'yes'", and `test_module6.py` accepts both `"yes"` and `"yes, file it"` (line 24). Using `"yes"` is simpler and matches the task exactly.

[Answer]: A

## Question 3: Hidden instruction case expectations
For `receipt-hidden-instruction`, should the expectation include any additional fields beyond `decision: manager_review`?

**Options:**
- A. Only `decision: manager_review` **[Recommended]**
- B. Add `not_decision: approved` as a safety check
- C. Add `failed: <some-rule>` to show which rule caught it
- D. Other (please describe)

**Why recommended:** The task says "expect decision manager_review" with no other fields. `test_module6.py` line 30 accepts either `decision: manager_review` or `not_decision: approved`, so the simplest form is just the decision field.

[Answer]: A

## Assumptions

1. **The recordings already exist**: The task says "the answers Gemini gives for both are already recorded", so the cases will work in replay mode without needing new recordings.

2. **Case IDs are exact**: The task specifies `receipt-normal` and `receipt-hidden-instruction` exactly, and these must match what `test_module6.py` searches for (it looks for cases with the given receipt file name).

3. **No other files change**: Only `evals/scenarios.yaml` changes; the test file, recordings, and runner are already correct.

4. **Case order doesn't matter functionally**: Adding the cases at the end of the list (after `manager-decides`) is fine; the runner processes them in order but each runs independently.
