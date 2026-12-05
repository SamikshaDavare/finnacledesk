# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)` to get matches with positions
- [x] Create a list to store matches: `[(match.start(), match.group(1), match.group(2))]`
- [x] Iterate through matches with their index to know the next rule's position
- [x] For each rule, extract text from end of heading line to start of next heading (or end of text)
- [x] Strip whitespace from the extracted text
- [x] Build the dict with rule_id, title, text, and full_content
- [x] Return the list of rule dicts

**Test:** Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`  
**Test:** Run `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Check if results are empty and return `[]` if so
- [x] Extract ids, distances, and metadatas from the query result
- [x] Build the results list by iterating through the returned data
- [x] For each result, calculate score: `max(0.0, min(1.0, 1.0 - distance))`
- [x] Build dict with rule_id, title, text, source from metadata, and the calculated score
- [x] Return the results list (already sorted best-first by Chroma)

**Test:** Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`  
**Test:** Run `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract the set of rule_ids from passages: `{p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to find all rule IDs in the reply
- [x] Create result list to maintain order
- [x] Create a set to track which IDs we've already added (for deduplication)
- [x] Iterate through found IDs, adding each to result only if: (a) it's in the passages set, and (b) we haven't added it yet
- [x] Return the result list

**Test:** Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`  
**Test:** Run `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`

### Step 4: Run all tests
- [x] Run `uv run pytest tests/test_module2.py` and verify all tests pass (live test skipped)
- [x] Check the summary line shows the correct pass count

### Step 5: Build the index with real data
- [x] Run `uv run build_index.py` 
- [x] Verify it ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created

### Step 6: Test with real queries via CLI
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response cites FIN-001
- [x] Check that citations only include rules mentioned in the reply
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation appears for FIN-099

### Step 7: Run validation checks
- [x] Run `uv run check.py` and verify all checks pass
- [x] Check each line shows PASS

### Step 8: Write test report
- [x] Document test results with quoted output from each command
- [x] Confirm all success criteria are met

## Code Quality Checks

- Use type hints as defined in the function signatures
- Follow the existing code style (4-space indents, docstrings)
- Keep error handling minimal - let exceptions propagate
- No logging calls needed (the functions are traced by their callers)
- No changes to imports or module-level constants

## Why This Order

1. **Split first** because the index building needs it, and it has no dependencies
2. **Search second** because it uses the given helpers and can be tested with fake data
3. **Filter last** because it's the simplest and completes the integration
4. **Tests after each** to catch issues early
5. **Full validation at the end** to verify the complete pipeline works

Each step is small and testable, so we can verify correctness incrementally rather than writing everything at once and debugging a large system.
