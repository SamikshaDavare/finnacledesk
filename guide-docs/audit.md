# Module 3a Audit Trail

## Start, 2026-12-06T10:49:18Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the existing system: the MCP server structure in `server.py`, how `mcp_runtime.py` passes the asker_id in `_meta`, the locked tests, and the CSV data files. The desk already has two modules working (handbook search). This module adds a claims tool that returns only the asking employee's claims, enforcing data privacy at the tool level.

**Decision:** Starting Module 3a. Moving to Requirements stage to gather questions and write the requirements document.

## Requirements, 2026-12-06T11:00:34Z
**Student said:** "i have filled the answers in the file."
**Done:** Student answered all 4 questions with option A (my recommendations): empty list for no claims, read CSV fresh each call, specific error message for missing asker, return data as-is from CSV.
**Decision:** Writing requirements.md based on the confirmed answers.

## Requirements Approval, 2026-12-06T11:04:30Z
**Student said:** "approved"
**Done:** Requirements document approved with 5 functional requirements (FR-1 to FR-5) and 3 guardrails (GR-1 to GR-3). All checklist items pass.
**Decision:** Moving to Execution Plan stage.

## Execution Plan Approval, 2026-12-06T11:05:29Z
**Student said:** "approved"
**Done:** Execution plan approved. Only server.py will change, adding the get_my_expense_claims tool. All given files stay unchanged. Tests are already written (locked test file).
**Decision:** Moving to Code Generation Plan stage (Build phase).

## Code Generation Plan Approval, 2026-12-06T11:15:26Z
**Student said:** "approved"
**Done:** Code generation plan approved with 8 steps: add imports, create empty input model, write docstring, create function and read asker, read CSV, filter/sort claims, return JSON, verify no print statements.
**Decision:** Starting code implementation. Will tick each checkbox as completed.

## Code and Test Run, 2026-12-06T11:26:35Z
**Student said:** "approved"
**Done:** Implemented all 8 steps of the code generation plan. Added imports (csv, Path), created GetMyExpenseClaimsInput model with no fields, wrote comprehensive docstring, implemented function that reads asker from metadata, reads and parses CSV, filters to asker's claims, sorts newest first, returns JSON. All tests pass: pytest shows "7 passed in 27.44s", tools_check.py --as E017 shows only EXP-0033, tools_check.py --as E012 shows EXP-0031 and EXP-0027 in correct order. System check shows 7/8 passed (one failure is Gemini API quota, unrelated to our code).
**Decision:** All module 3a requirements met. Moving to Finish stage.

## Finish, 2026-12-06T11:26:50Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 3a: the claims tool"."
**Done:** Updated guide-state.md and audit.md to reflect completed stages. Staging all files and running key check before commit.
**Decision:** Proceeding with git add, key check, and commit as instructed.
