# Requirements: Module 2 - RAG over the handbook

## Goal

The desk answers Finance questions using the company handbook instead of Gemini's memory. The finance team can verify every answer because the desk shows only rule IDs that the search actually found, never made-up rule IDs like FIN-099.

## Functional Requirements

### FR1: Split handbook into rule passages
The handbook must be split into one passage per rule (12 rules total). Each passage contains:
- **rule_id**: The rule identifier (e.g., "FIN-001")
- **title**: The rule title (e.g., "Meals")
- **text**: The rule content from the end of its heading to the start of the next heading, including any sub-lists
- **full_content**: The combined text that gets embedded: `"{rule_id} {title}\n\n{text}"`

A rule starts with a heading matching the pattern `### **[A-Z]+-\d{3} Title**` (after markdown cleaning). The text includes everything up to the next `###` heading or end of file.

**Test**: `test_the_handbook_splits_into_its_12_rules()` checks we get exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 contains "2,500" (from its grade limits) but not "FIN-003" (the next rule).

### FR2: Search by semantic similarity
Given a question, return the TOP_K (5) most similar rule passages using embedding-based search. Each result includes the passage's metadata (rule_id, title, text, source) plus a **score** from 0 to 1 indicating closeness.

The score is calculated as `max(0, min(1, 1 - cosine_distance))`, clamping to the [0, 1] range. Results are sorted best-first by score.

**Test**: `test_the_closest_rule_comes_first()` uses a fake embedder to verify the best match appears first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` confirms descending score order and all required fields.

### FR3: Filter to real rule IDs only
Extract rule IDs from Gemini's reply that actually appear in the search results. Return them in the order the reply first mentions them, deduplicated. Rule IDs the search didn't find (like made-up FIN-099) are never returned.

Use regex pattern `\b[A-Z]+-\d{3}\b` to find IDs in the reply, then keep only those where `rule_id` matches a passage from the search.

**Test**: `test_only_rule_ids_the_search_found_are_kept()` verifies that when passages contain FIN-001 and FIN-003, but the reply mentions "FIN-099 and FIN-001", only ["FIN-001"] is returned. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms the handler shows FIN-001 as a citation but not FIN-099.

## Guardrails

**G1: No hallucinated sources** - `found_rule_ids()` uses plain Python string matching with no AI call. It filters the reply's mentions against the passages list, so a rule ID not in the search results can never be returned. This is enforced by checking membership in the passages before adding to the output list.

**G2: Text boundaries prevent rule contamination** - Each rule's text is extracted by finding the next `###` heading (or end of file) and taking everything in between. This ensures FIN-001's text doesn't include FIN-003's content, keeping citations accurate.

**G3: Score validity** - Scores are clamped to [0, 1] using `max(0, min(1, ...))` even if cosine distance is negative or > 1, ensuring confidence calculations in the handler always work with valid probabilities.

**G4: Preserves reply order** - `found_rule_ids()` maintains the order Gemini cites rules, so the first-mentioned rule appears first in the citations list. This helps the finance team see which rule Gemini considered primary.

## How Requirements Are Tested

- **Unit tests** (`tests/test_module2.py`): 6 tests check splitting, searching with a fake index, and ID filtering, all without needing a Gemini API key.
- **Build verification** (`uv run build_index.py`): Must end with "Rules indexed: 12".
- **Live query tests** (success criteria 3 & 4): Ask about meal limits (should cite FIN-001) and ask about FIN-099 (should cite nothing).
- **Validation** (`uv run check.py`): Checks code style, type hints, and no leaked keys.

The combination ensures the desk gives verifiable, handbook-grounded answers the finance team can trust.
