# Requirement Verification Questions

## Question 1: Rule evaluation order when multiple rules fail
When a claim fails more than one rule (for example, it's both a duplicate and over the meal limit), which rule's refusal takes precedence?

**Options:**
A. FIN-008 (duplicate) always takes precedence
B. FIN-003 (deadline) takes precedence over meal limit, but duplicates take precedence over everything
C. The first rule that fails in the order: meal limit, then deadline, then duplicate
D. Other (please describe)

**Recommended:** B - The locked test `test_a_duplicate_wins_over_the_deadline` shows that FIN-008 takes precedence. The order in the docstring is FIN-001, FIN-003, then FIN-008, suggesting we check in that order but duplicates always win.

**Reason:** Duplicates are a data integrity issue (someone trying to claim twice), which is more serious than being late or over-limit.

[Answer]: B

---

## Question 2: Vendor normalization details
When comparing vendors for duplicates, "ignoring capitals and extra spaces" - does this mean:

**Options:**
A. Convert to lowercase and collapse multiple spaces to one, keeping leading/trailing spaces
B. Convert to lowercase, collapse multiple spaces to one, and strip leading/trailing spaces
C. Only collapse multiple spaces, preserve case
D. Other (please describe)

**Recommended:** B - Strip and collapse, then lowercase. This catches "Cafe Aroma", " CAFE  AROMA ", "cafe aroma" as the same vendor.

**Reason:** Most robust against data entry variations while staying simple.

[Answer]: B

---

## Question 3: Date comparison calculation
When checking if an expense is within 30 days, should the calculation be:

**Options:**
A. today - expense_date <= 30 days (30 days old passes, 31 fails)
B. expense_date + 30 days >= today (can claim up to and including day 30)
C. Both are mathematically equivalent
D. Other (please describe)

**Recommended:** C - They're equivalent. The test shows expense on 2026-11-09, today 2026-12-09 (exactly 30 days) passes; 2026-11-08 (31 days) fails.

**Reason:** Either calculation works; I'll use (today - expense_date).days <= max_age_days for clarity.

[Answer]: A

---

## Question 4: Handling empty or unknown grade
When an employee's grade is empty or not in the meal_limit dict:

**Options:**
A. Refuse the claim (decided_by FIN-001)
B. Send to manager_review with no decided_by
C. Treat as if the check passed and continue to other rules
D. Other (please describe)

**Recommended:** B - The test `test_no_known_limit_for_the_grade_goes_to_the_manager` and the docstring say "anything not clearly fine goes to manager_review". An unknown grade isn't clearly fine, but it's not a refusal.

**Reason:** A missing grade might be a data issue, not the employee's fault. A person should decide.

[Answer]: B

---

## Question 5: Check recording format
Each check must record what was compared. For the meal limit check, what level of detail?

**Options:**
A. Just the values: "₹2501 against ₹2500"
B. The employee context too: "Grade 3: ₹2501 against limit ₹2500"
C. Minimal: "amount vs limit"
D. Other (please describe)

**Recommended:** B - Gives context for someone reading the audit trail. They can see which grade's limit was used.

**Reason:** The test `test_each_check_says_what_was_compared` asserts check["checked"] is truthy and meaningful. Including the grade makes it complete.

[Answer]: B

---

## Question 6: Duplicate check phrasing
For the duplicate check, what should the "checked" field say?

**Options:**
A. "No earlier claim with vendor 'Cafe Aroma' on 2026-12-07" (when it passes)
B. "Checked 15 earlier claims for duplicate of (Cafe Aroma, 2026-12-07)"
C. "Vendor 'Cafe Aroma', date 2026-12-07: not in earlier claims"
D. Other (please describe)

**Recommended:** C - States what was checked (the vendor and date) and the result, without being verbose.

**Reason:** Concise, informative, and works for both pass and fail cases.

[Answer]: C

---

## Assumptions

Based on the locked tests and docstring, I'm assuming:

1. **Date inputs are always valid ISO format strings** (YYYY-MM-DD) that can be parsed to datetime.date.
2. **Amount is always a valid number** (int or float) in the claim dict.
3. **Earlier claims list may be empty** (a first-time claimant).
4. **The rules dict always contains the required keys** (meal_limit, max_age_days) in the correct format.
5. **Vendor comparison is case-insensitive and space-insensitive only** - no other normalization like removing punctuation or accents.
6. **A claim with amount exactly at the limit passes FIN-001** (test confirms this).
7. **All three checks must be recorded in the checks list** even if an earlier rule causes a refusal (the full audit trail).
