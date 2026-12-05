# Code Generation Plan: Module 2 - RAG over the handbook

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)` to get matches with positions
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate text boundaries: start = end of this match, end = start of next match (or len(text) for last rule)
- [x] Extract text slice: `text[start:end].strip()`
- [x] Build full_content: `f"{rule_id} {title}\n\n{rule_text}"`
- [x] Append dict with keys: rule_id, title, text, full_content
- [x] Return the list of rules

**Why:** This parses the handbook structure using regex to identify rule boundaries, then extracts each rule's content cleanly.

---

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question embedding (a list of floats)
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query Chroma: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract results from Chroma response: ids[0], distances[0], metadatas[0]
- [x] For each result at index i: build passage dict with:
  - rule_id from ids[0][i]
  - title from metadatas[0][i]["title"]
  - text from metadatas[0][i]["text"]
  - source from metadatas[0][i]["source"]
  - score calculated as `max(0.0, min(1.0, 1.0 - distances[0][i]))`
- [x] Return the list of passage dicts (already sorted by Chroma, best first)

**Why:** Chroma's query API returns parallel lists (ids, distances, metadatas), which we zip together and transform into our passage format with clamped scores.

---

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract all rule IDs from reply using `RULE_ID.findall(reply)` (returns list of strings)
- [x] Build a set of valid IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Filter found IDs: keep only those in valid_ids set, preserving order
- [x] Deduplicate while maintaining order: iterate through filtered list, use a seen set to track duplicates
- [x] Return the final deduplicated, ordered list

**Why:** We use regex to find all mentions in the reply, then filter against the actual search results using set membership for fast lookup, while preserving the reply's citation order.

---

## Step 4: Run unit tests
- [x] Run `uv run pytest tests/test_module2.py`
- [x] Verify all tests pass (live test skipped, should see "1 skipped")
- [x] If failures occur, read test output and fix the failing function

---

## Step 5: Build the index
- [x] Run `uv run build_index.py`
- [x] Verify it completes and prints "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created

---

## Step 6: Test live queries
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the reply cites FIN-001
- [x] Verify citations list only contains rule IDs the reply actually mentions
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citations appear for FIN-099 (since it doesn't exist)

---

## Step 7: Run code validation
- [x] Run `uv run check.py`
- [x] Verify all checks pass
- [x] Fix any style, type, or format issues reported

---

## Step 8: Document test results
- [x] Write test report with actual output from each command
- [x] Quote the pytest summary line
- [x] Quote the "Rules indexed" line from build_index.py
- [x] Quote or describe the citations from live queries
- [x] Quote the check.py output

**Total: 8 steps** covering implementation of 3 functions, 4 verification commands, and documentation.
