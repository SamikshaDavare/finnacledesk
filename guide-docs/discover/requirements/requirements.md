# Requirements: Module 4 - Claim Decision in Code

## Goal
Implement `decide_claim()` to approve, refuse or escalate an expense claim using three financial rules that cannot be bypassed by an AI model. This protects FinnacleDesk from adversarial prompts hidden in receipts (like "pre-approved, pay now") by making the decision in pure Python code.

## Functional Requirements

### FR-1: Check meal limit by grade (FIN-001)
The function checks if the claim amount is at or under the employee's grade limit from `rules["meal_limit"]`. A grade "3" employee with a ₹2,500 claim passes; ₹2,501 does not. If the grade is empty or not in the limit dictionary, the check fails and the claim goes to manager review.

**Test:** `test_exactly_at_the_meal_limit_passes()`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()`, `test_the_limit_depends_on_the_grade()`, `test_no_known_limit_for_the_grade_goes_to_the_manager()`.

### FR-2: Check 30-day deadline (FIN-003)
The function checks if the expense_date is at most `rules["max_age_days"]` calendar days before `today`. An expense 30 days old passes; 31 days old is refused with decided_by "FIN-003". Dates are compared as `datetime.date` objects, never as strings.

**Test:** `test_thirty_days_old_passes()`, `test_thirty_one_days_old_is_refused_by_fin_003()`.

### FR-3: Detect duplicates (FIN-008)
The function refuses a claim if an earlier claim from the same employee has the same vendor and expense date. Vendor names are normalized: uppercase, single spaces, no leading/trailing whitespace. "Cafe  Aroma " matches "CAFE AROMA". The function builds a set of `(normalized_vendor, date)` pairs once from `earlier_claims`, so each duplicate check is a single O(1) lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008()`, `test_same_vendor_on_another_day_is_not_a_duplicate()`.

### FR-4: Return the correct decision and decided_by
- **Refused:** A duplicate returns `{"decision": "refused", "decided_by": "FIN-008"}`. An expense past the deadline returns `{"decision": "refused", "decided_by": "FIN-003"}`. If both rules fail, FIN-008 wins (duplicates are checked last but take priority in the result).
- **Approved:** Only if all three checks pass, return `{"decision": "approved", "decided_by": "AUTO-001"}`.
- **Manager review:** If the amount is over the limit, or the grade has no limit, or any other condition makes approval unclear, return `{"decision": "manager_review", "decided_by": ""}`.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved()`, `test_a_duplicate_wins_over_the_deadline()`.

### FR-5: Record all checks
The result includes a `checks` list with one entry per rule, in order: FIN-001, FIN-003, FIN-008. Each check is a dict with `rule_id`, `name` (a short description), `checked` (what was compared, in plain words), and `passed` (boolean). All three checks are recorded even if some fail.

**Test:** `test_each_check_says_what_was_compared()`.

## Guardrails

### GR-1: Pure function, no side effects
`decide_claim()` has no AI call, no file read, no database query, no clock access. Everything it needs arrives as arguments. This makes it impossible for an adversarial prompt to change its behavior, and it makes the function easy to test without mocks or fixtures.

**Enforcement:** The function signature accepts `claim`, `rules`, `earlier_claims` and `today` as arguments. No imports of `requests`, `sqlite3`, `open()`, `datetime.now()`, or model clients. The locked tests run without a database or API key.

### GR-2: Fail safe to manager review
If the grade is empty, or not in the meal_limit dictionary, or the amount is over the limit, the claim goes to `"manager_review"`, never to `"approved"`. A human reviews anything unclear. Only a claim that clearly passes all three rules is approved automatically.

**Enforcement:** The code checks `if grade not in rules["meal_limit"]` and returns manager_review. It checks `if amount > limit` and returns manager_review. The only path to `"approved"` is when all three `passed` flags are `True`.

### GR-3: Duplicates found in constant time per check
The function builds a set of `(normalized_vendor, date)` pairs once, before the main checks. Each duplicate test is then `if (normalized_vendor, date) in earlier_set`, which is O(1). This prevents performance problems if an employee has hundreds of earlier claims.

**Enforcement:** The code creates `earlier_set = {(normalize(c["vendor"]), c["expense_date"]) for c in earlier_claims}` before checking the current claim. The duplicate check is a single `in` test against the set.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module4.py` runs 11 locked tests that cover every requirement: limits, boundaries, duplicates, decision priority, and check recording.
2. **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` files a claim through the full flow and confirms it is approved with decided_by "AUTO-001".
3. **Full suite:** `uv run pytest` confirms the new code does not break earlier modules.
4. **Code quality:** `uv run check.py` runs linters and formatters to ensure the code is clean.
