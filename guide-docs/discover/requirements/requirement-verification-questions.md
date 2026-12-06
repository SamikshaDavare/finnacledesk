# Requirement Verification Questions - Module 4

## Question 1: Duplicate detection vendor normalization
When comparing vendor names to find duplicates, we need to ignore capitals and extra spaces. Should we also handle other variations?

**Options:**
- A. Only normalize capitals and spaces: "Cafe  Aroma" matches "CAFE AROMA" (recommended)
- B. Also remove punctuation: "Café Aroma" matches "Cafe Aroma"
- C. Also fix common misspellings
- D. Other (please describe)

**Why I recommend A:** The docstring says exactly "ignoring capitals and extra spaces", and the locked test checks "Cafe  Aroma " against "CAFE AROMA". Doing more than asked could cause false positives (two different vendors that happen to match after aggressive normalization).

[Answer]: A

---

## Question 2: Checks array order and content
The result includes a `checks` array where each check records `rule_id`, `name`, `checked`, and `passed`. Should the checks appear in the same order the rules are evaluated?

**Options:**
- A. Yes, checks in the order the rules run: FIN-001, then FIN-003, then FIN-008 (recommended)
- B. All checks run and are recorded even after one fails
- C. Stop recording checks after the first failure
- D. Other (please describe)

**Why I recommend A:** The locked test `test_a_claim_that_passes_all_three_rules_is_approved()` checks that `[c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]`, which means all three checks must be recorded in that order, even if some fail.

[Answer]: A

---

## Question 3: Exact boundary at 30 days
The docstring says "an expense at most max_age_days old passes (30 days passes, 31 fails)". Should we interpret this as calendar days from the expense date to today?

**Options:**
- A. Yes, (today - expense_date).days <= 30 passes (recommended)
- B. Count business days only
- C. Use hours instead of days for precision
- D. Other (please describe)

**Why I recommend A:** The locked tests `test_thirty_days_old_passes()` with expense_date "2026-11-09" and `test_thirty_one_days_old_is_refused_by_fin_003()` with "2026-11-08" (both against TODAY = date(2026, 12, 9)) confirm this: 30 days exactly passes, 31 fails.

[Answer]: A

---

## Assumptions

1. **Vendor normalization:** To normalize a vendor name for duplicate detection, I will convert it to uppercase and collapse all runs of whitespace to single spaces, then strip leading/trailing spaces: `" ".join(vendor.strip().upper().split())`.

2. **Date comparison:** I will parse the expense_date string from the claim (format "YYYY-MM-DD") into a `datetime.date` object before comparing it with `today`.

3. **Empty grade:** If the employee's grade is an empty string or not in the meal_limit dictionary, the claim cannot be approved automatically and goes to "manager_review" with decided_by "".

4. **Check content:** Each check's `checked` field will contain a human-readable description of what was compared (e.g., "₹2,600 against the grade 3 limit of ₹2,500" or "expense date 2026-11-08 is 31 days old, over the 30-day limit").

5. **Check names:** I'll use clear names like "Meal limit for grade", "Within 30-day deadline", and "Not a duplicate".

6. **Rule priority:** If multiple rules fail, the decision is based on the first failure in order: duplicates (FIN-008) beat deadline failures (FIN-003), which the locked test `test_a_duplicate_wins_over_the_deadline()` confirms.
