# Requirements Verification Questions - Module 3a

## Question 1: Handling missing or empty claims
If an employee has no expense claims in the CSV (like E999 in the test), what should the tool return?

**Options:**
- A. An empty list `[]`
- B. An error message saying "No claims found"
- C. `null`
- D. Other (please describe)

**Recommended:** A
**Why:** The test `test_an_unknown_employee_gets_no_claims` expects an empty list. This is consistent with how search results work: no matches returns an empty list, not an error.

[Answer]: A

---

## Question 2: CSV parsing
Should the tool read and parse `data/expense_claims.csv` directly on each call, or should we add any caching?

**Options:**
- A. Read and parse the CSV file fresh on every tool call
- B. Cache the parsed data in memory when the server starts
- C. Use a database instead of CSV
- D. Other (please describe)

**Recommended:** A
**Why:** The module is about tool security (reading the asker correctly), not performance. For a student learning environment with ~6 claims, fresh reads keep the code simple and show the data flow clearly. Caching can come later if needed.

[Answer]: A

---

## Question 3: Error message for missing asker
When a call has no `asker_id` in the meta, what should the error message say?

**Options:**
- A. "No asker_id provided"
- B. "Missing asker information in request"
- C. "This tool requires asker_id in request metadata"
- D. Other (please describe)

**Recommended:** C
**Why:** It's specific about what's missing (asker_id) and where it should be (request metadata). The test checks that "asker" appears in the error message, so any of these would pass, but C is most informative for debugging.

[Answer]: C

---

## Question 4: Date and amount formatting
The CSV has dates like "2026-12-07" and amounts as plain numbers like "4200". Should the tool transform these or return them as-is from the CSV?

**Options:**
- A. Return exactly as stored in CSV (string dates YYYY-MM-DD, numeric amounts)
- B. Parse dates to date objects and format amounts with currency symbols
- C. Convert dates to a different format (like DD/MM/YYYY)
- D. Other (please describe)

**Recommended:** A
**Why:** The test `test_each_claim_has_the_described_fields` expects `claim["expense_date"] == "2026-12-07"` as a string. The CSV is already in YYYY-MM-DD format. The description will state amounts are in rupees, so the AI model understands the unit without needing a symbol in the data.

[Answer]: A

---

## Assumptions

1. **CSV structure is stable:** The CSV column names and structure in `data/expense_claims.csv` won't change during this module.

2. **One asker per call:** Each MCP tool call has exactly one `asker_id` or none. We don't need to handle multiple askers in one call.

3. **Employee IDs are unique:** Each `employee_id` in the CSV uniquely identifies one employee. No duplicates or variations (like "E012" vs "e012").

4. **Sorting by newest first means submitted_on:** The phrase "newest first" refers to the `submitted_on` date column, not `expense_date`. Claims submitted more recently appear first in the results.

5. **CSV is UTF-8:** The CSV file uses UTF-8 encoding, which Python's default CSV reader handles correctly.

6. **Standard library CSV is sufficient:** We'll use Python's built-in `csv` module, not pandas or other external CSV libraries. The dataset is small enough (~6 rows) that this is appropriate.
