# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting a rule's text, should it include:
- A) Only the paragraph(s) under that rule's heading, stopping at the next ### heading
- B) Everything from the heading to the next heading, including any sub-lists (> * items)
- C) The heading line itself plus the content below it
- D) Other (please describe)

**Recommended: B** - The tests show that FIN-001's text should contain "2,500" (from the grade limits list), so the text includes the lists under each rule.

[Answer]: B

---

## Question 2: Score calculation from Chroma distance
Chroma returns a cosine distance. The score should be:
- A) The distance as-is (0 to 2)
- B) 1 minus the distance, clamped to [0, 1]
- C) 1 minus the distance, allowing negative values
- D) Other (please describe)

**Recommended: B** - The test expects a score "almost 1" for the same direction, and all scores between 0 and 1.

[Answer]: B

---

## Question 3: Order of found_rule_ids
When the reply mentions "FIN-003 and FIN-001", which order should found_rule_ids return?
- A) The order they appear in the reply: ["FIN-003", "FIN-001"]
- B) Sorted by rule ID: ["FIN-001", "FIN-003"]
- C) Sorted by search score (best match first)
- D) Other (please describe)

**Recommended: A** - The docstring says "in the order the reply first names them", so we preserve the reply's order.

[Answer]: A

---

## Question 4: Handling duplicate rule IDs in reply
If the reply mentions "FIN-001" three times, should found_rule_ids return:
- A) ["FIN-001"] (deduplicated, keeping first mention)
- B) ["FIN-001", "FIN-001", "FIN-001"] (all occurrences)
- C) Count them and return once with metadata
- D) Other (please describe)

**Recommended: A** - The test shows "FIN-001 is covered (FIN-001)" should return just ["FIN-001"], so we deduplicate.

[Answer]: A

---

## Question 5: Negative scores from cosine distance
If Chroma returns a distance > 1 (possible with cosine in opposite directions), should the score be:
- A) Set to 0 (clamp negative scores)
- B) Allow negative scores
- C) This can't happen with cosine similarity
- D) Other (please describe)

**Recommended: A** - The test checks "all(0.0 <= s <= 1.0 for s in scores)", so we clamp to [0, 1].

[Answer]: A

---

## Question 6: Empty passages in search
If the handbook index exists but the search finds no results (empty collection or query error), should search() return:
- A) An empty list []
- B) Raise an exception
- C) Return a default message passage
- D) Other (please describe)

**Recommended: A** - The handler already checks `if passages:`, so an empty list is the natural way to signal "no results".

[Answer]: A

---

## Assumptions

1. **RULE_ID_PATTERN is correct**: The given pattern `r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'` matches the handbook's format after `clean_markdown()` removes the bold markers, leaving `### FIN-001 Meals`.

2. **Chroma query returns standard format**: We assume `collection.query()` returns a dict with 'ids', 'distances', 'metadatas', 'documents' as standard Chroma API.

3. **No partial matches**: For `found_rule_ids()`, we use the given RULE_ID pattern (capital letters, hyphen, three digits) to find IDs in the reply, not fuzzy matching.

4. **The 12 rules are**: FIN-001, FIN-003, FIN-004, FIN-005, FIN-006, FIN-007, FIN-008, FIN-009, FIN-010, FIN-011, FIN-014, AUTO-001 (I counted from the handbook).

5. **Sections without rule IDs are skipped**: The handbook has headers like "## Expense rules" and "## Who approves a claim" which have no rule ID, so they're not passages.

6. **TOP_K is already defined**: `handbook_search.py` has `TOP_K = 5`, so we return at most 5 passages.
