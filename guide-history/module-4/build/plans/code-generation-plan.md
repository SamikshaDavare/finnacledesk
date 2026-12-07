# Code Generation Plan: Module 4 - decide_claim()

## Steps

### Step 1: Parse the expense date
- [x] Convert the claim's `expense_date` string (format "YYYY-MM-DD") to a `datetime.date` object using `date.fromisoformat()`.
- [x] This allows date arithmetic for the 30-day check and ensures we compare dates as dates, not strings.

### Step 2: Normalize the current claim's vendor
- [x] Define a helper function `normalize_vendor(vendor: str) -> str` that converts to uppercase, strips leading/trailing spaces, and collapses multiple spaces to single spaces: `" ".join(vendor.strip().upper().split())`.
- [x] Apply this to the claim's vendor name.
- [x] This normalization matches the locked test: "Cafe  Aroma " becomes "CAFE AROMA".

### Step 3: Build the duplicate detection set
- [x] Create a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims`.
- [x] For each earlier claim, normalize its vendor with the helper function and pair it with its expense_date.
- [x] This set allows O(1) duplicate lookup: `if (normalized_vendor, expense_date) in earlier_set`.

### Step 4: Check FIN-001 meal limit by grade
- [x] Extract the employee's grade from the claim.
- [x] Look up the grade in `rules["meal_limit"]`.
- [x] If the grade is empty or not in the dictionary, the check fails (passed = False).
- [x] If the grade exists, compare the claim amount against the limit: `amount <= limit` passes.
- [x] Record the check with rule_id "FIN-001", name "Meal limit for grade", a description of what was compared (e.g., "₹2,600 against the grade 3 limit of ₹2,500"), and the passed boolean.

### Step 5: Check FIN-003 30-day deadline
- [x] Calculate the age of the expense: `age_days = (today - expense_date).days`.
- [x] Compare against `rules["max_age_days"]`: `age_days <= max_age_days` passes.
- [x] Record the check with rule_id "FIN-003", name "Within 30-day deadline", a description (e.g., "expense date 2026-11-08 is 31 days old, over the 30-day limit"), and the passed boolean.

### Step 6: Check FIN-008 duplicate detection
- [x] Test if `(normalized_vendor, expense_date)` is in the earlier_set.
- [x] If it is in the set, the check fails (passed = False, it's a duplicate).
- [x] If it's not in the set, the check passes (passed = True, not a duplicate).
- [x] Record the check with rule_id "FIN-008", name "Not a duplicate", a description (e.g., "vendor 'CAFE AROMA' on 2026-12-07: matches an earlier claim" or "no duplicate found"), and the passed boolean.

### Step 7: Determine the decision and decided_by
- [x] Check if FIN-008 failed (duplicate): return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`.
- [x] Check if FIN-003 failed (past deadline): return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`.
- [x] Check if FIN-001 failed (over limit or no limit for grade): return `{"decision": "manager_review", "decided_by": "", "checks": checks}`.
- [x] If all three checks passed: return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`.
- [x] This order ensures duplicates win over deadline failures (per the locked test `test_a_duplicate_wins_over_the_deadline`).

### Step 8: Run the locked tests
- [x] Execute `uv run pytest tests/test_module4.py` and confirm all 11 tests pass.
- [x] Quote the summary line showing the pass count.

### Step 9: Run the full test suite
- [x] Execute `uv run pytest` to confirm earlier modules' tests still pass.
- [x] Quote the summary line.

### Step 10: Run the integration test
- [x] Execute `uv run ask.py --receipt receipts/RC-14.png --as E012` to file a receipt.
- [x] Execute `uv run ask.py "Yes, file it" --as E012` to confirm.
- [x] Verify the response shows "Approved automatically (AUTO-001)".
- [x] Quote the relevant output.

### Step 11: Run code quality checks
- [x] Execute `uv run check.py` to run linting and formatting.
- [x] Confirm every line passes.
- [x] Quote the final result.

### Step 12: Write the test report
- [x] Create a short test report quoting the real output from steps 8-11.
- [x] This report goes into the audit trail and proves the code works.
