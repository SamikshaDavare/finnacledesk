# Execution plan: Module 3b — The guard and the agent

## Files to change

### 1. `guard.py` — Add the privacy guard function
**Current state:** Contains only the stub `refusal_for()` that raises NotImplementedError.

**Changes:**
- Implement `refusal_for(text, asker_id)` to scan the message text for staff IDs using regex pattern `\bE\d{3}\b` (case-insensitive)
- Extract all matching staff IDs from the text
- If any ID differs from `asker_id` (case-insensitive comparison), return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
- If no IDs found, or only the asker's own ID appears, return `None`

**Why this order:** The guard must work first, as it's called before the agent in handler.py.

### 2. `agent.py` — Build the LangGraph agent
**Current state:** Contains only the stub `answer()` that raises NotImplementedError, plus the `MAX_AI_CALLS = 4` constant.

**Changes:**
- Import necessary types: `TypedDict` for state, `StateGraph`, `START`, `END` from langgraph.graph
- Import the model_tools helpers: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Define a `State` TypedDict with fields: `conversation` (list of Content), `reply` (str), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list)
- Define `model_step(state)`: calls the model with current conversation and tools, appends its reply to conversation, records an ai_step, accumulates tokens, extracts reply text
- Define `tool_step(state)`: for each tool call in the last model reply, calls the tool with asker_id metadata, collects results, appends tool_reply to conversation, records tool_step entries
- Define `should_continue(state)`: returns "tools" if the model requested tools AND ai_calls < MAX_AI_CALLS, else returns "end"
- Build the StateGraph: add model_step and tool_step nodes, add conditional edge from model_step, add edge from tool_step back to model_step, set entry point to model_step
- Compile and invoke the graph with initial state
- Return the final state as a dict with the required fields

**Why this order:** The agent depends on the guard being done (conceptually), and it's the core piece that uses LangGraph.

## Tests to write

No new test files needed. The module provides `tests/test_module3b.py` which is locked. All tests are already written:
- Guard tests: refuse other IDs, allow own ID or no ID
- Agent tests: tool calling, step order, token accumulation, 4-call limit
- Integration test: two messages through the chat page route

If I find edge cases during development, I can add a `tests/test_module3b_extra.py` file, but the locked tests should be sufficient.

## What I will NOT do

Per the module's rules and the requirements out-of-scope section:

- **Not changing** `handler.py`, `model_tools.py`, `mcp_runtime.py` — these are given and work correctly
- **Not changing** `tests/test_module3b.py` — this file is locked
- **Not adding** conversation memory across messages
- **Not adding** functionality for the agent to ask clarifying questions back to the user
- **Not adding** a YAML configuration file for allowed employee IDs
- **Not adding** any other files beyond `guard.py` and `agent.py` (and optionally one extra test file if needed)
- **Not changing** the pinned version of langgraph (stays at 1.2.16)
- **Not refactoring** existing code for style or structure — only filling in the two empty functions

## Development approach

1. **Guard first:** Implement and verify the guard with the guard-specific tests
2. **Agent structure:** Set up the LangGraph StateGraph skeleton with state definition and nodes
3. **Agent logic:** Fill in the model_step and tool_step logic using the model_tools helpers
4. **Agent routing:** Implement the conditional edge logic for the 4-call limit
5. **Integration test:** Verify the full flow through handler.py and the chat page route
6. **Validation:** Run all tests, ask.py commands, and check.py

This is a small, focused module: two functions in two files, with clear interfaces and comprehensive tests already provided.
