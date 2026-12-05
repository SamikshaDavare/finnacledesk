# Requirements - Module 2: RAG over the Handbook

## Goal
Add retrieval-augmented generation (RAG) to FinnacleDesk so it answers finance questions using the company handbook instead of Gemini's general knowledge. The finance team must be able to trust every citation: only rules the search actually found can appear as sources.

## Functional Requirements

### FR1: Split handbook into rule passages
The handbook must be parsed into individual rules, one passage per rule. Each rule has a heading matching the pattern `### **RULE-ID Title**` (e.g., `### **FIN-001 Meals**`). Each passage contains:
- `rule_id`: The rule identifier (e.g., "FIN-001")
- `title`: The rule name (e.g., "Meals")
- `text`: The rule's content from the end of its heading to the start of the next rule heading
- `full_content`: The text that gets embedded, formatted as `"{rule_id} {title}\n\n{text}"`

**Tested by:** Test `test_the_handbook_splits_into_its_12_rules()` checks that exactly 12 rules are extracted. Test `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 has the correct structure and that its text stops before FIN-003 starts.

### FR2: Search by semantic similarity
Given a question, find the TOP_K (5) most relevant handbook passages using embeddings and cosine similarity. Each result includes the passage metadata and a score from 0 to 1, where 1 is a perfect match and 0 is completely unrelated. Results are ordered best-first.

The score is calculated as `max(0, min(1, 1 - cosine_distance))` to ensure it stays in the range [0, 1] even if Chroma returns unexpected distance values.

**Tested by:** Test `test_the_closest_rule_comes_first()` uses a fake index where the question vector points directly at FIN-003, verifying it returns first with a score near 1. Test `test_passages_are_best_first_with_all_their_fields()` confirms results are sorted by score descending and contain all required fields.

### FR3: Filter out hallucinated rule IDs
When Gemini cites rules in its reply, only show as sources the rule IDs that the search actually found. If Gemini invents a rule ID like "FIN-099" that wasn't in the search results, it must not appear in the citations list.

Rule IDs are extracted case-sensitively using the pattern `\b[A-Z]+-\d{3}\b`. Each ID is returned at most once, in the order the reply first mentions it.

**Tested by:** Test `test_only_rule_ids_the_search_found_are_kept()` verifies that FIN-099 is filtered out when it doesn't appear in the passages. Test `test_a_made_up_rule_is_never_shown_as_a_source()` checks the full integration: handler receives passages for FIN-001 and FIN-011, Gemini's reply mentions FIN-001 and the made-up FIN-099, and only FIN-001 appears in citations.

## Guardrails

### G1: No changes to given code
The download, embedding, and storage logic in `build_index.py`, the helper functions in `handbook_search.py` (`open_collection`, `embed_question`), and all of `handler.py`, `main.py`, and the locked test file must not be modified. Only the three specified functions change.

**How enforced:** The execution plan explicitly lists what changes and what doesn't. Code review before commit verifies no drift.

### G2: No API keys in code or logs
API keys must remain in `.env` and never appear in code, test output, or git commits.

**How enforced:** The key check command `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` runs before commit and must return nothing. The check.py validation never prints key values.

### G3: Exact library versions
ChromaDB must stay at version 1.5.9 as pinned in pyproject.toml. The implementation must use Chroma's actual API, not assumed behavior.

**How enforced:** `uv.lock` pins the version. If uncertain about an API detail, check Chroma 1.5.9 documentation, not memory.

## Test Strategy

Each requirement is tested at three levels:

1. **Unit tests** (`tests/test_module2.py`): Test each function in isolation using fake data, no API key needed
2. **Integration test** (Module 2 success criteria): Run the full pipeline with `build_index.py` and `ask.py` 
3. **Validation** (`check.py`): Verify the index exists and the system is ready

The locked test file uses a fake embedder and ephemeral Chroma collection so tests run fast and don't depend on external services. The live test (marked `@pytest.mark.live`) is skipped by default and only runs when explicitly enabled with `RUN_LIVE=1`.

## Success Criteria

The module is complete when:

1. ✅ All tests in `tests/test_module2.py` pass (live test skipped)
2. ✅ `uv run build_index.py` outputs "Rules indexed: 12"
3. ✅ `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
4. ✅ `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. ✅ `uv run check.py` passes all checks

Each criterion must be verified with real output printed to the terminal, not from memory or expectation.
