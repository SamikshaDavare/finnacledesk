# Execution Plan: Module 3a - Expense Claims Tool

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Why:** This is the MCP server file where all tools are defined. The module prompt says to add the tool here, and the existing `search_handbook` tool shows the pattern to follow.

**Changes:**
- Import `csv` and `Path` (from pathlib) at the top
- Create an empty Pydantic model `GetMyExpenseClaimsInput` with no fields
- Add the `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Takes only `ctx: Context` as a parameter (no user inputs)
  - Reads the asker ID with `asker_id_from(ctx)`
  - Raises an error if `asker_id` is None
  - Reads and parses `data/expense_claims.csv`
  - Filters claims where `employee_id` matches the asker
  - Sorts by `submitted_on` descending (newest first)
  - Returns the filtered claims as JSON

## Tests to Write

**No new test files.** The locked test file `tests/test_module3a.py` already contains all required tests:
- `test_the_tool_exists` - verifies the tool is registered with MCP
- `test_an_employee_sees_only_their_own_claims` - E017 gets only EXP-0033
- `test_claims_come_newest_first` - E012 gets claims in correct order
- `test_each_claim_has_the_described_fields` - all CSV fields are present
- `test_the_tool_takes_no_inputs` - input schema has no properties
- `test_a_call_with_no_asker_is_refused` - error when no asker_id
- `test_an_unknown_employee_gets_no_claims` - E999 gets empty list

## Tests to Run

After implementing the tool:
1. `uv run pytest tests/test_module3a.py` - all 7 tests must pass
2. `uv run tools_check.py --as E017` - should list only EXP-0033
3. `uv run tools_check.py --as E012` - should list EXP-0031 and EXP-0027
4. `uv run check.py` - all existing system checks must still pass

## What We Will NOT Do

- **Not changing** `mcp_runtime.py` - it already passes `asker_id` in the meta correctly
- **Not changing** `tests/test_module3a.py` - it's locked
- **Not changing** the CSV data files - they are given
- **Not changing** `handler.py` or the agent logic - that's Module 3b
- **Not adding** caching, performance optimization, or query filters - out of scope
- **Not creating** extra test files - the locked tests are sufficient

## Order of Work

1. Read `data/expense_claims.csv` to confirm the structure
2. Add imports to `server.py` (csv, Path if not already imported)
3. Create the empty `GetMyExpenseClaimsInput` Pydantic model
4. Write the `get_my_expense_claims` function following the `search_handbook` pattern
5. Test with `uv run pytest tests/test_module3a.py`
6. Test with `uv run tools_check.py --as E017` and `--as E012`
7. Run `uv run check.py` to ensure no regressions

## Verification

The module is complete when:
- All 7 tests in `test_module3a.py` pass
- `tools_check.py --as E017` shows only EXP-0033
- `tools_check.py --as E012` shows only E012's two claims in the right order
- `check.py` passes all checks
- Only `server.py` has changed (verify with `git status`)
