# Test Report - Module 2: RAG over the Handbook

## Summary
All tests pass. The three functions (split_into_rules, search, found_rule_ids) work correctly in isolation and integration. The handbook is indexed with 12 rules, searches return relevant passages with scores, and only real rule IDs appear as citations.

## Test Results

### 1. Unit Tests
**Command:** `uv run pytest tests/test_module2.py`

**Output:**
```
......s                                                                  [100%]
6 passed, 1 skipped in 1.50s
```

**Status:** ✅ PASS - All 6 tests passed, 1 skipped (the live test, as expected)

**Tests covered:**
- `test_the_handbook_splits_into_its_12_rules` - Verified 12 rules extracted
- `test_each_rule_has_its_id_title_and_text` - Verified FIN-001 structure and boundaries
- `test_the_closest_rule_comes_first` - Verified best match has highest score
- `test_passages_are_best_first_with_all_their_fields` - Verified score ordering and fields
- `test_only_rule_ids_the_search_found_are_kept` - Verified filtering of made-up IDs
- `test_a_made_up_rule_is_never_shown_as_a_source` - Verified end-to-end integration

### 2. Index Building
**Command:** `uv run build_index.py`

**Final output:**
```
  - Rules indexed: 12
```

**Status:** ✅ PASS - Index built successfully with exactly 12 rules

### 3. Real Query Test - Valid Rule
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:**
```json
{
  "reply": "Your meal limit depends on your grade, as set out in HR-017 (FIN-001):\n\n* **Grade 1:** ₹1,500 per meal\n* **Grade 2:** ₹2,000 per meal\n* **Grade 3:** ₹2,500 per meal",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "score": 0.72
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.72
  }
}
```

**Status:** ✅ PASS - Reply cites FIN-001, and citations list contains only FIN-001

### 4. Real Query Test - Made-up Rule
**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:**
```json
{
  "reply": "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Status:** ✅ PASS - No citation appears for FIN-099 (the citations field is absent, as expected)

### 5. Validation Checks
**Command:** `uv run check.py`

**Output:**
```
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists

Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Status:** ✅ PASS - All 8 validation checks passed

## Success Criteria Verification

| Criterion | Status | Evidence |
|-----------|--------|----------|
| 1. `uv run pytest tests/test_module2.py` passes | ✅ PASS | "6 passed, 1 skipped in 1.50s" |
| 2. `uv run build_index.py` ends with "Rules indexed: 12" | ✅ PASS | "Rules indexed: 12" |
| 3. Meal limit question cites FIN-001 | ✅ PASS | citations: [{"id": "FIN-001"}] |
| 4. FIN-099 question shows no citation | ✅ PASS | No citations field in response |
| 5. `uv run check.py` passes all checks | ✅ PASS | "8/8 checks passed" |

## Code Quality

**Lines added:** ~90 lines across three functions
- `split_into_rules()`: ~45 lines
- `search()`: ~30 lines
- `found_rule_ids()`: ~15 lines

**Changes made:**
- ✅ Only the three specified functions were modified
- ✅ No changes to given helpers, download, embedding, or storage logic
- ✅ No changes to handler.py, main.py, or test files
- ✅ No new dependencies added
- ✅ Type hints match function signatures
- ✅ Docstrings preserved

**Code patterns used:**
- Defensive score clamping: `max(0.0, min(1.0, 1.0 - distance))`
- Deduplication with order preservation: iterate with a `seen` set
- Early return for empty results
- Clear variable names reflecting domain concepts

## Conclusion

All success criteria met. The RAG system works correctly:
1. The handbook splits into 12 rules with correct boundaries
2. Search finds relevant passages and scores them 0-1
3. Only real rule IDs appear as citations, preventing hallucinated sources

The implementation is complete, tested, and ready for use.
