# Execution Plan - Module 2: RAG over the Handbook

## Overview
This module adds three functions to enable retrieval-augmented generation. The work is small and focused: fill in three function bodies that are already called by the existing code.

## Files to Change

### 1. `build_index.py` - Add rule splitting
**Function:** `split_into_rules(text: str) -> list[dict]`

**What it does:** Parses the cleaned handbook markdown and extracts each rule as a separate passage.

**Implementation approach:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings and their positions
- For each match, extract the rule_id (group 1) and title (group 2)
- Extract text from the end of the heading to the start of the next heading (or end of document)
- Strip leading/trailing whitespace from the text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return a list of dicts with rule_id, title, text, and full_content

**Why this works:** The regex pattern already correctly identifies rule headings. By finding all matches first, we know where each rule starts and ends.

### 2. `handbook_search.py` - Add search function
**Function:** `search(question: str) -> List[dict]`

**What it does:** Finds the TOP_K most relevant handbook passages for the question.

**Implementation approach:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract results from the query response (ids, distances, metadatas)
- Calculate score as `max(0, min(1, 1 - distance))` for each result
- Build a list of dicts with rule_id, title, text, source (from metadata) and score
- Return the list (already in best-first order from Chroma)

**Why this works:** Chroma's query method returns results sorted by distance (closest first). Converting distance to score gives us the [0,1] range the UI expects.

### 3. `handbook_search.py` - Add citation filtering
**Function:** `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**What it does:** Extracts rule IDs from the reply, keeping only those that appear in the passages.

**Implementation approach:**
- Extract the set of rule_ids from passages for fast lookup
- Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in the reply
- Iterate through the found IDs, keeping only the first occurrence of each
- Filter to include only IDs that exist in the passages set
- Return the filtered list in order

**Why this works:** The regex finds all mentions, we deduplicate while preserving order, and the set lookup ensures we only keep IDs the search actually found.

## Tests to Run

### During development
- `uv run pytest tests/test_module2.py -v` - Run after each function is complete

### Final validation
1. `uv run pytest tests/test_module2.py` - All tests pass, live test skipped
2. `uv run build_index.py` - Should end with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` - Should cite FIN-001
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - Should show no citation for FIN-099
5. `uv run check.py` - All checks pass

## What We Will NOT Do

- ❌ Modify the download logic or fallback to local handbook
- ❌ Change the embedding generation (stays with Gemini embedding-2, task type RETRIEVAL_DOCUMENT)
- ❌ Alter the Chroma storage logic or collection settings
- ❌ Modify `open_collection()` or `embed_question()` helper functions
- ❌ Change `handler.py`, `main.py`, or the UI
- ❌ Modify the locked test file `tests/test_module2.py`
- ❌ Add new dependencies or change library versions
- ❌ Build additional features like caching, reranking, or query expansion

## Estimated Effort
Small: Three focused functions, ~50-80 lines of code total. Each function has clear inputs, outputs, and test coverage. No new dependencies or infrastructure changes.

## Risks and Mitigations

**Risk:** Chroma API might behave differently than expected  
**Mitigation:** The tests use a fake index with known data, so we'll catch API issues immediately

**Risk:** Regex might not match all rule IDs correctly  
**Mitigation:** The RULE_ID_PATTERN is already defined and tested in the existing code

**Risk:** Score calculation might give unexpected values  
**Mitigation:** Use defensive clamping with max(0, min(1, ...)) to ensure valid range

## Success Criteria
This plan is successful when all five validation commands pass with real output showing:
- 12 rules indexed
- Correct citations for real rules
- No citations for made-up rules
- All automated tests passing
