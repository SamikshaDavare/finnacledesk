# Code Generation Plan: Module 3a - Expense Claims Tool

This plan breaks down the implementation into small, verifiable steps. Each checkbox will be ticked as the step is completed.

## Step 1: Add necessary imports
- [x] Add `import csv` to the imports section at the top of `finnacle_mcp_server/server.py`
- [x] Add `from pathlib import Path` if not already present

**Why:** We need `csv` to read the CSV file and `Path` to build the file path to `data/expense_claims.csv`.

## Step 2: Create the empty input model
- [x] Add a Pydantic model `GetMyExpenseClaimsInput` with `class Config: extra = "forbid"` to ensure it truly accepts no fields

**Why:** This enforces that the tool has no inputs at all. Even though we won't use this model in the function signature (since there are no inputs), having it documents the design and matches the pattern from `SearchHandbookInput`.

## Step 3: Write the tool's docstring
- [x] Write a comprehensive docstring for `get_my_expense_claims` that describes:
  - What it returns (JSON list of the asker's expense claims)
  - Each field: `claim_id`, `employee_id`, `expense_date` (YYYY-MM-DD), `vendor`, `category`, `amount` (in rupees), `status`, `decided_by`, `submitted_on` (YYYY-MM-DD)
  - That it takes no input
  - That claims are sorted newest first by submission date

**Why:** The AI model reads this description to decide when to call the tool and what to expect. This is part of FR-5.

## Step 4: Create the function signature and read the asker
- [x] Add `@mcp.tool()` decorator
- [x] Define `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Inside the function, call `asker_id = asker_id_from(ctx)` to read the asker
- [x] Add a check: `if asker_id is None: raise ValueError("This tool requires asker_id in request metadata")`
- [x] Add logging: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** This enforces GR-1 (asker from metadata) and GR-2 (reject calls without asker). The `asker_id_from()` helper already exists in the file.

## Step 5: Read and parse the CSV file
- [x] Build the path: `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open and read the CSV with `csv.DictReader`
- [x] Store all rows in a list

**Why:** `Path(__file__).parent.parent` goes up from `finnacle_mcp_server/server.py` to the project root, then into `data/`. DictReader gives us each row as a dictionary with column names as keys.

## Step 6: Filter and sort the claims
- [x] Filter the claims list to include only rows where `row["employee_id"] == asker_id`
- [x] Sort the filtered claims by `row["submitted_on"]` in descending order (newest first)
- [x] Convert the amount field from string to int: `int(row["amount"])`

**Why:** This implements FR-1 (only the asker's claims) and FR-2 (newest first). The CSV stores amounts as strings, but we need numbers in the JSON output.

## Step 7: Return the result as JSON
- [x] Use `json.dumps(claims, ensure_ascii=False)` to return the claims list as a JSON string
- [x] Match the pattern from `search_handbook`: return a JSON string, not a Python object

**Why:** MCP tools return strings. The `ensure_ascii=False` preserves any Unicode characters in vendor names or categories.

## Step 8: Verify no print statements
- [x] Review the entire tool implementation to confirm no `print()` calls exist, only `logger.info()`

**Why:** GR-3 requires logging to stderr only. Standard output breaks the MCP protocol.

---

## Checklist Verification

After all steps are complete, verify against the Code Generation Plan checklist:

- The asker is read with `getattr(ctx.request_context.meta, "asker_id", None)` (via `asker_id_from()`)
- A Pydantic model that accepts no fields checks the input (even if it's not used in practice)
- The tool's description states what it returns, each field format, and that it takes no input
- The server logs to stderr only (using `logger`)
- `mcp` stays at 1.30.0 (no changes to pyproject.toml)
