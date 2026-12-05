# Test Report: Module 2 - RAG over the handbook

## Unit Tests

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** All tests passed

**Output:**
```
======================== 6 passed, 1 skipped in 2.05s =========================
```

**Details:**
- 6 tests passed: handbook splitting, search with fake index, and rule ID filtering all work correctly
- 1 test skipped: the live test (requires RUN_LIVE=1 environment variable)

---

## Index Building

**Command:** `uv run build_index.py`

**Result:** Index built successfully

**Output:**
```
  - Rules indexed: 12
```

**Full context:**
```
2026-12-05 16:55:15,351 - __main__ - INFO - ✓ Index building complete!
2026-12-05 16:55:15,351 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-05 16:55:15,351 - __main__ - INFO -   - Index: chroma_data/
2026-12-05 16:55:15,351 - __main__ - INFO -   - Rules indexed: 12
```

The handbook was downloaded, cleaned, split into 12 rules, embedded with Gemini, and stored in ChromaDB.

---

## Live Query 1: Meal Limit

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** Reply cites FIN-001, and only FIN-001 appears in citations

**Citations:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
    "source": "FinWorks Finance Policy",
    "score": 0.72
  }
]
```

**Confidence:**
```json
"confidence": {
  "level": "verified",
  "score": 0.72
}
```

The reply mentions FIN-001 and HR-017. Only FIN-001 appears in citations because that's the only rule the search found (HR-017 is an HR policy, not in the finance handbook).

---

## Live Query 2: Non-existent Rule

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** No citations for FIN-099 (correctly filtered out)

**Reply:**
```
"The handbook passages provided do not cover rule FIN-099. Please ask the Finance team."
```

**Citations:** None (empty)

**Confidence:**
```json
"confidence": {
  "level": "unsure",
  "score": 0.75,
  "note": "The answer cites no handbook rule."
}
```

Gemini's reply correctly states FIN-099 isn't covered. The reply doesn't cite any rule IDs, so there are no citations. This proves the guardrail works: made-up rule IDs never appear as sources.

---

## Code Validation

**Command:** `uv run check.py`

**Result:** All checks passed

**Output:**
```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Checks verified:**
- PASS: All .env settings have values
- PASS: GET / returns the chat page
- PASS: GET /api/employees returns staff list
- PASS: POST /api/chat returns reply, steps, usage
- PASS: Gemini answers test question
- PASS: LangSmith tracing is configured
- PASS: handle() returns a reply
- PASS: Handbook index exists

---

## Summary

All success criteria met:

1. ✅ Unit tests pass: `6 passed, 1 skipped in 2.05s`
2. ✅ Index built: `Rules indexed: 12`
3. ✅ Meal query cites FIN-001, with only FIN-001 in citations
4. ✅ FIN-099 query shows no citations (made-up ID filtered out)
5. ✅ Code validation: `8/8 checks passed`

The three functions work correctly:
- **split_into_rules()**: Parses 12 rules from the handbook
- **search()**: Finds closest passages using embeddings and returns scores 0-1
- **found_rule_ids()**: Filters reply mentions to only real rule IDs in search results
