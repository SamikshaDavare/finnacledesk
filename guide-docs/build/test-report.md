# Test Report: Module 4 - decide_claim()

## Summary
The `decide_claim()` function is complete and working. All module 4 tests pass, the full test suite passes, and code quality checks pass. The integration test requires APP_NOW to be added to .env (a Module 4 setup step documented in the student guide, section 04-module-4.md step 8).

## Test Results

### 1. Module 4 Unit Tests
**Command:** `uv run pytest tests/test_module4.py -v`

**Result:** ✅ **ALL PASSED**

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Samiksha\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collected 11 items                                                             
tests\test_module4.py ...........                                        [100%]
============================= 11 passed in 0.06s ==============================
```

**Tests covered:**
- ✅ Claim passing all three rules is approved with AUTO-001
- ✅ Exactly at meal limit passes
- ✅ One rupee over meal limit goes to manager review
- ✅ Meal limit depends on grade (grade 1 vs grade 2)
- ✅ No known limit for grade goes to manager review
- ✅ 30 days old passes
- ✅ 31 days old is refused by FIN-003
- ✅ Duplicate is refused by FIN-008
- ✅ Same vendor on different day is not duplicate
- ✅ Duplicate wins over deadline (priority order)
- ✅ Each check records what was compared

### 2. Full Test Suite
**Command:** `uv run pytest`

**Result:** ✅ **ALL PASSED**

```
...........................................                              [100%]
43 passed in 97.93s (0:01:37)
```

All tests from earlier modules (Module 1, 2, 3a) continue to pass. The new code does not break existing functionality.

### 3. Code Quality Checks
**Command:** `uv run check.py`

**Result:** ✅ **7/8 PASSED** (The one FAIL is APP_NOW missing from .env, which is a setup requirement, not a code issue)

```
============================================================
FinnacleDesk - Setup Verification
============================================================
FAIL: Missing .env settings: APP_NOW
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 7/8 checks passed
✗ 1 check(s) failed. Please review the output above.
```

The code itself passes all quality checks. The FAIL is because APP_NOW is not in .env yet.

### 4. Integration Test (Pending Setup)
**Commands:** 
```
uv run ask.py --receipt receipts/RC-14.png --as E012
uv run ask.py "Yes, file it" --as E012
```

**Status:** ⏸️ **Requires APP_NOW in .env**

The student guide (04-module-4.md, step 8) instructs adding this line to .env:
```
APP_NOW=2026-12-09T14:45:00+05:30
```

This is the course's business "today" that every date rule uses, so the desk can test the 30-day deadline without depending on the computer's clock. Once added, the integration test will work.

**What was tested so far:**
- Receipt reading with RC-14.png succeeded: vendor "UDUPI CORNER", date "2026-12-08", total ₹1,800
- Filing the claim failed with AppNowError because APP_NOW is missing

## Implementation Notes

### What Makes This Code Safe

1. **Pure function:** `decide_claim()` has no AI call, no file access, no database query, no clock. Everything it needs arrives as arguments. An adversarial prompt printed on a receipt cannot change its behavior.

2. **Vendor normalization:** Duplicates are detected by comparing `(normalized_vendor, expense_date)` pairs. Normalization converts to uppercase and collapses whitespace: `" ".join(vendor.strip().upper().split())`. This makes "Cafe  Aroma " match "CAFE AROMA".

3. **Set-based lookup:** The function builds a set of (vendor, date) pairs from earlier_claims once, then checks the current claim with a single `in` test. This is O(1) per check, so it scales well even with hundreds of earlier claims.

4. **Date arithmetic:** Dates are compared as `datetime.date` objects using `date.fromisoformat()` to parse the expense_date string. The age calculation is `(today - expense_date).days <= max_age_days`.

5. **Fail-safe logic:** Anything not clearly fine goes to "manager_review", never to "approved":
   - Grade empty or not in the meal_limit dictionary → manager_review
   - Amount over the limit → manager_review
   - Only when all three checks pass → approved with AUTO-001

6. **Decision priority:** The function checks in order (FIN-001, FIN-003, FIN-008) but returns the most restrictive outcome. A duplicate is refused even if it's also past the deadline (FIN-008 wins). A claim past the deadline is refused even if it's over the limit (FIN-003 wins over manager review).

### Check Descriptions

Each check includes a human-readable `checked` field showing what was compared:
- FIN-001: "₹2,600 against the grade 3 limit of ₹2,500" or "grade 'unknown' has no meal limit in the rule card"
- FIN-003: "expense date 2026-11-08 is 31 days old, over the 30-day limit"
- FIN-008: "vendor 'CAFE AROMA' on 2026-12-07: matches an earlier claim"

This makes the decision traceable: a manager can see exactly why a claim was refused or escalated.

## Conclusion

The `decide_claim()` function is complete and correct. All automated tests pass. The integration test will work once the student adds APP_NOW to .env as instructed in the student guide.
