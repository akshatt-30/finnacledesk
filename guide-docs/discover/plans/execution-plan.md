# Execution Plan: Module 2 - RAG over the handbook

## Files to Change

### 1. `build_index.py` - Add `split_into_rules()`
**What:** Implement the function that breaks the cleaned handbook text into 12 rule passages.

**How:** Use `re.finditer()` with the given `RULE_ID_PATTERN` to find all rule headings. For each match, extract the rule_id (group 1) and title (group 2). The text is everything from the end of this heading to the start of the next heading (or end of file). Build the full_content string as `f"{rule_id} {title}\n\n{text}"`.

**Why this order:** This must be done first because the other functions depend on the handbook being indexed, and build_index.py creates that index.

---

### 2. `handbook_search.py` - Add `search()`
**What:** Implement semantic search over the handbook using embeddings and Chroma.

**How:** 
1. Call `embed_question(question)` to get the question's vector
2. Call `open_collection()` to get the Chroma collection
3. Call `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
4. Transform Chroma's response into our passage format: for each result, build a dict with rule_id, title, text, source (from metadata) and score (calculated as `max(0, min(1, 1 - distance))`)
5. Return the list sorted by score descending (best first)

**Why this order:** After the handbook is indexed, we need search before we can test the full flow.

---

### 3. `handbook_search.py` - Add `found_rule_ids()`
**What:** Filter rule IDs from the reply to only those the search actually found.

**How:**
1. Use `RULE_ID.findall(reply)` to extract all rule ID mentions from the reply
2. Create a set of rule_ids from the passages list for fast lookup
3. Keep only IDs that are in the passages set, preserving reply order
4. Deduplicate while maintaining order (use a seen set)
5. Return the filtered list

**Why this order:** This can be done after search() since it's independent, but it makes sense to complete all handbook_search.py functions together.

---

## Tests to Run

### Unit tests (no API key needed)
- `uv run pytest tests/test_module2.py` - All 6 tests must pass (live test skipped)

### Build verification
- `uv run build_index.py` - Must complete and show "Rules indexed: 12"

### Live queries (with API key)
- `uv run ask.py "What is my meal limit?" --as E012` - Should cite FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012` - Should show no citations

### Code validation
- `uv run check.py` - All checks must pass

---

## What We Will NOT Do

- **Not changing handler.py** - It already calls `search()` and `found_rule_ids()` correctly
- **Not changing the given helpers** - `open_collection()`, `embed_question()`, `embed_passages()`, `build_index()`, and `download_handbook()` work as-is
- **Not changing tests** - `tests/test_module2.py` is locked; we won't modify it
- **Not adding new features** - Only filling the three required functions, nothing extra
- **Not changing chromadb version** - Keeping it at 1.5.9 as pinned
- **Not touching .env** - Keys stay there, never printed
- **Not changing main.py or ui/** - The web interface works as-is

---

## Summary

**One unit of work:** Fill three functions in two files (`build_index.py` and `handbook_search.py`), then verify with tests and live queries. The handbook is already downloaded and saved; the embedding and indexing infrastructure is already built; the handler already orchestrates the search. We're just filling in the three missing pieces that make RAG work.
