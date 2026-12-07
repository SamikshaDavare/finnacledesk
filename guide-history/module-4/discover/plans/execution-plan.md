# Execution Plan: Module 4 - Claim Decision in Code

## Files to Change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function body to implement the three rules: FIN-001 meal limit by grade, FIN-003 30-day deadline, FIN-008 duplicate detection.

**How:** 
- Parse the expense_date string to a `datetime.date` object
- Normalize the vendor name: uppercase, single spaces
- Build a set of (normalized_vendor, date) pairs from earlier_claims for O(1) duplicate lookup
- Check FIN-001: compare amount against `rules["meal_limit"][grade]`, handling missing or empty grade
- Check FIN-003: calculate `(today - expense_date).days` and compare against `rules["max_age_days"]`
- Check FIN-008: test if `(normalized_vendor, expense_date)` is in the earlier set
- Record all three checks with rule_id, name, checked description, and passed boolean
- Return the appropriate decision based on which checks passed

**Why this file:** The docstring contract defines the function signature and return shape. The locked tests expect this exact function in this file.

## Tests to Run

### 1. Module 4 unit tests
**Command:** `uv run pytest tests/test_module4.py`

**What it tests:** All 11 locked tests covering meal limits, grade boundaries, 30-day deadline, duplicates, decision priority (duplicate beats deadline), and check recording.

### 2. Full test suite
**Command:** `uv run pytest`

**What it tests:** Every test from earlier modules (Module 1, 2, 3a) to ensure the new code doesn't break existing functionality.

### 3. Integration test through ask.py
**Command:** 
```
uv run ask.py --receipt receipts/RC-14.png --as E012
uv run ask.py "Yes, file it" --as E012
```

**What it tests:** The full flow from receipt photo to decision, confirming the claim is approved with decided_by "AUTO-001". Uses RC-14 (not RC-01) to avoid creating a duplicate for the student's own testing.

### 4. Code quality checks
**Command:** `uv run check.py`

**What it tests:** Linting (ruff), formatting (ruff format), and type hints, ensuring the code is clean and follows project conventions.

## What I Will Not Do

- **Not changing the given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, and the locked test file `tests/test_module4.py` are given and work correctly. I will read them for context but not modify them.

- **Not adding complexity:** The function implements only the three rules described in the docstring. No additional rules, no configuration, no error handling beyond what the requirements specify (manager review for unclear cases).

- **Not using external libraries:** The function uses only standard library imports already present (`datetime.date`). No new dependencies.

- **Not adding a test file:** The locked tests cover every requirement. If the student wants additional tests later, they can be added in a separate file, but that's outside this module's scope.
