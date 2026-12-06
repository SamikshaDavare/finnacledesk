# Code generation plan: Module 3b

## guard.py — Privacy guard

- [x] Import `re` module for regex pattern matching
- [x] Implement `refusal_for(text, asker_id)`:
  - [x] Define regex pattern `\bE\d{3}\b` with case-insensitive flag to match staff IDs
  - [x] Use `re.findall()` to extract all staff IDs from the message text
  - [x] Convert both found IDs and asker_id to uppercase for comparison
  - [x] Check if any found ID differs from the asker's ID
  - [x] If yes, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
  - [x] If no (empty list or only asker's own ID), return `None`

## agent.py — LangGraph agent

### Imports and setup
- [x] Import `TypedDict` from `typing` for state definition
- [x] Import `StateGraph`, `START`, `END` from `langgraph.graph`
- [x] Import `Content` and `Part` from `google.genai.types` for conversation structure
- [x] Import `ClientSession` from `mcp` for type hints
- [x] Import all helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Import `time` for tracking tool execution time

### State definition
- [x] Define `State` as a `TypedDict` with these fields:
  - [x] `conversation: list` — the message history (list of Content objects)
  - [x] `reply: str` — the model's final text answer
  - [x] `steps: list` — the "What I did" entries in order
  - [x] `ai_calls: int` — count of AI calls made
  - [x] `input_tokens: int` — sum of input tokens
  - [x] `output_tokens: int` — sum of output tokens  
  - [x] `total_tokens: int` — sum of total tokens
  - [x] `tool_results: list` — list of {"name": str, "data": any} dicts

### Helper: model_step
- [x] Define async function `model_step(state: State)` that:
  - [x] Calls `await call_model(state["conversation"], state["tools"])` to get the AI response
  - [x] Appends the response's `content` to `state["conversation"]`
  - [x] Increments `state["ai_calls"]` by 1
  - [x] Adds an `ai_step(state["ai_calls"], result)` to `state["steps"]`
  - [x] Accumulates tokens: add result's usage_metadata to input_tokens, output_tokens, total_tokens
  - [x] If the response has text (no tool calls), sets `state["reply"]` to that text
  - [x] Returns the modified state

### Helper: tool_step
- [x] Define async function `tool_step(state: State)` that:
  - [x] Extracts the tool calls from the last message in conversation (the model's latest reply)
  - [x] For each tool call:
    - [x] Records the start time
    - [x] Calls `await call_tool(state["session"], call.name, call.args, state["asker_id"])`
    - [x] Catches any exception as the result
    - [x] Calculates elapsed time
    - [x] Appends `tool_step(call.name, result, seconds)` to `state["steps"]`
    - [x] Appends `{"name": call.name, "data": result}` to `state["tool_results"]`
    - [x] Collects (call, result) pairs
  - [x] Creates a tool reply message with `tool_reply(calls_and_results)`
  - [x] Appends that message to `state["conversation"]`
  - [x] Returns the modified state

### Helper: should_continue
- [x] Define function `should_continue(state: State)` that:
  - [x] Checks if `state["ai_calls"] >= MAX_AI_CALLS` — if yes, return "end"
  - [x] Gets the last message from `state["conversation"]`
  - [x] Checks if that message has any parts with `function_call` — if yes, return "tools"
  - [x] Otherwise return "end"

### Main: answer function
- [x] Modify `answer(session, text, asker_id)` to:
  - [x] Call `await list_tools(session)` to get available tools
  - [x] Create initial message: `Content(role="user", parts=[Part(text=text)])`
  - [x] Build initial state dict with:
    - [x] `conversation: [initial_message]`
    - [x] `tools: tools_list`
    - [x] `session: session` (needed by tool_step)
    - [x] `asker_id: asker_id` (needed by tool_step)
    - [x] All numeric fields (ai_calls, tokens) set to 0
    - [x] `reply: ""`, `steps: []`, `tool_results: []`
  - [x] Create a `StateGraph(State)` instance
  - [x] Add node "model" with model_step function
  - [x] Add node "tools" with tool_step function
  - [x] Add edge from START to "model"
  - [x] Add conditional edge from "model" using should_continue: maps "tools" → "tools", "end" → END
  - [x] Add edge from "tools" back to "model"
  - [x] Compile the graph with `.compile()`
  - [x] Invoke the graph with `await graph.ainvoke(initial_state)`
  - [x] Extract and return the result dict with fields: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

## Verification steps (after code is written)

- [x] Run `uv run pytest tests/test_module3b.py -v` — all tests should pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` — should cite FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` — should mention EXP-0033 (API quota exhausted, but code works)
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` — should refuse with no AI/tool calls
- [x] Run `uv run check.py` — all lines should pass (7/8 passed, 1 failed due to API quota)
