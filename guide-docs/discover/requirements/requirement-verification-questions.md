# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When splitting rules, the handbook has a "How to claim" section at the end that is not a numbered rule. Should this be:

**A. Ignored** - Only split sections matching the RULE_ID_PATTERN (recommended)  
**B. Included** - As a final passage with no rule_id  
**C. Attached** - Appended to the last rule (AUTO-001)  
**D. Other** (please describe)

**Recommended:** A - Ignore it. The pattern defines what a rule is, and only rules get indexed.

**Reasoning:** The tests expect exactly 12 rules, matching the 12 headings with rule IDs in the handbook.

[Answer]: A

---

## Question 2: Score clamping
The score formula is `1 - cosine_distance`. Chromadb's cosine distance should be in [0, 2], giving scores in [-1, 1]. Should scores below 0 be:

**A. Clamped to 0** - Using `max(0, 1 - distance)` (recommended)  
**B. Left as negative** - Return the raw calculation  
**C. Clamped to [0, 1]** - Using `max(0, min(1, 1 - distance))`  
**D. Other** (please describe)

**Recommended:** C - Clamp to [0, 1]. The requirement says "between 0 and 1", and the test checks `0.0 <= s <= 1.0`.

**Reasoning:** Defensive programming ensures the score stays in the documented range even if Chroma returns unexpected values.

[Answer]: C

---

## Question 3: Rule ID extraction order
When extracting rule IDs from Gemini's reply, if the reply says "See FIN-001 and FIN-003, especially FIN-001", should the result be:

**A. First appearance** - ["FIN-001", "FIN-003"] in order first seen (recommended)  
**B. All appearances** - ["FIN-001", "FIN-003", "FIN-001"] with duplicates  
**C. Sorted** - ["FIN-001", "FIN-003"] in alphabetical order  
**D. Other** (please describe)

**Recommended:** A - First appearance only, no duplicates. The requirement says "in the order the reply first names them".

**Reasoning:** The word "first" means we track only the initial mention of each rule ID.

[Answer]: A

---

## Question 4: Case sensitivity for rule IDs
When matching rule IDs in Gemini's reply, if the reply says "fin-001" or "Fin-001", should this:

**A. Match** - Case-insensitive matching (fin-001 matches FIN-001)  
**B. Not match** - Case-sensitive only (only FIN-001 matches) (recommended)  
**C. Normalize** - Convert reply to uppercase first  
**D. Other** (please describe)

**Recommended:** B - Case-sensitive. The RULE_ID pattern in `handbook_search.py` uses `\b[A-Z]+-\d{3}\b` which requires uppercase.

**Reasoning:** The existing regex pattern defines the format, and Gemini should return uppercase rule IDs since that's what the passages show.

[Answer]: B

---

## Question 5: Empty search results
If `open_collection().query()` returns no results (empty list), should `search()`:

**A. Return empty list** - [] (recommended)  
**B. Raise an exception** - To indicate something went wrong  
**C. Return a default passage** - Some fallback text  
**D. Other** (please describe)

**Recommended:** A - Return an empty list. The handler already handles empty passages gracefully.

**Reasoning:** An empty search result is valid (e.g., if the index is empty during development), and handler.py already checks `if passages:`.

[Answer]: A

---

## Question 6: Rule text whitespace
When extracting a rule's text, should whitespace be:

**A. Stripped** - Remove leading/trailing whitespace only (recommended)  
**B. Left as-is** - Keep all whitespace from the markdown  
**C. Normalized** - Collapse multiple spaces/newlines  
**D. Other** (please describe)

**Recommended:** A - Strip leading and trailing whitespace. The requirement says "with spaces trimmed".

**Reasoning:** Clean boundaries make the text easier to read and embed, and the test checks for specific text content.

[Answer]: A

---

## Assumptions

Based on the code and tests, I'm making these assumptions:

1. **The handbook format is stable**: Rules always start with `### **RULE-ID Title**` and the RULE_ID_PATTERN correctly identifies all rules.

2. **Chroma query returns standard format**: The collection.query() method returns a dict with "ids", "distances", "metadatas", and "documents" keys as per Chroma 1.5.9 API.

3. **One passage per rule**: Each rule becomes exactly one document in the index, identified by its rule_id.

4. **TOP_K constant is sufficient**: Returning 5 passages (TOP_K=5) gives enough context for Gemini to answer most questions.

5. **Embeddings are already normalized**: Gemini's embedding API returns unit vectors, so cosine distance is in the expected range.

6. **Handler integration works**: The handler.py already has the logic to call search() and found_rule_ids(); we just need to implement them correctly.
