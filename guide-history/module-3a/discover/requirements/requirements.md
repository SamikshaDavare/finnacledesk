# Requirements: Module 3a - Expense Claims Tool

## Goal
Add a secure MCP tool `get_my_expense_claims` that returns an employee's own expense claims. The tool enforces data privacy: an employee sees only their own claims, never another employee's claims, regardless of how the AI model phrases the request.

## Functional Requirements

### FR-1: Tool returns only the asker's claims
The tool reads `data/expense_claims.csv` and returns only the claims where `employee_id` matches the asker's ID. If the asker has no claims (or the employee ID doesn't exist in the CSV), the tool returns an empty list `[]`.

**Test:** `test_an_employee_sees_only_their_own_claims` calls the tool as E017 and verifies it returns only claim EXP-0033. `test_an_unknown_employee_gets_no_claims` verifies E999 gets an empty list.

### FR-2: Claims are sorted newest first
Claims are sorted by `submitted_on` date in descending order: the most recently submitted claim appears first in the returned list.

**Test:** `test_claims_come_newest_first` calls the tool as E012 and verifies the claims list is `["EXP-0031", "EXP-0027"]` in that order (EXP-0031 was submitted 2026-12-02, EXP-0027 on 2026-11-21).

### FR-3: Each claim includes all CSV fields
Each claim in the returned JSON list includes: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates are returned as YYYY-MM-DD strings, amounts as numbers representing rupees.

**Test:** `test_each_claim_has_the_described_fields` checks that all fields are present and that `expense_date` is a string in YYYY-MM-DD format.

### FR-4: Tool has no inputs
The tool accepts no parameters. The Pydantic input model has no fields, so the AI model has no way to specify an employee ID or any other argument.

**Test:** `test_the_tool_takes_no_inputs` reads the tool's input schema and verifies the `properties` object is empty.

### FR-5: Tool description guides the AI model
The tool's docstring describes what it returns (a JSON list of expense claims), each field and its format (dates as YYYY-MM-DD, amounts in rupees), and explicitly states it takes no input.

**Test:** Manual review of the docstring during code review. The AI model will read this description when deciding whether to call the tool.

## Guardrails

### GR-1: Asker ID comes from request metadata only
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object attribute, not a dictionary. The desk (via `mcp_runtime.py`) sets this value; the AI model never sees or controls it.

**Enforcement:** The tool has no input parameters. The only way to know who is asking is from `request_context.meta`, which the MCP runtime sets outside the model's control.

**Test:** Code review confirms `getattr()` is used correctly and that the tool has no inputs.

### GR-2: Calls without an asker are rejected
If `asker_id` is `None` (not present in the metadata), the tool raises an error immediately with the message "This tool requires asker_id in request metadata". The tool does not proceed to read the CSV or return any data.

**Enforcement:** The first line of the tool checks `if asker_id is None: raise ValueError(...)`.

**Test:** `test_a_call_with_no_asker_is_refused` calls the tool without setting `meta` and verifies the result has `isError=True` and the error message contains "asker".

### GR-3: No data leakage through logging
The MCP server logs only to standard error (using `logger.info()` or similar), never to standard output. Standard output is reserved for the MCP protocol; a single `print()` breaks the connection between the desk and the server.

**Enforcement:** Use `logger = logging.getLogger(__name__)` and call `logger.info()` for logging. Never call `print()`.

**Test:** Code review confirms no `print()` statements exist in the tool. Integration test (`uv run tools_check.py`) succeeds, proving the MCP connection stays intact.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module3a.py` - all 7 locked tests must pass.
2. **Integration test as E017:** `uv run tools_check.py --as E017` returns exactly one claim (EXP-0033) with employee_id E017.
3. **Integration test as E012:** `uv run tools_check.py --as E012` returns exactly two claims (EXP-0031, EXP-0027), both for E012, in that order.
4. **System check:** `uv run check.py` passes all existing checks (the tool doesn't break the rest of the desk).

## Out of Scope
- Building the agent that decides when to call this tool (Module 3b)
- Caching or performance optimization of CSV reads
- Validating CSV data integrity or handling malformed CSV files
- Supporting queries or filters on claims (by date range, status, etc.)
