# Requirement verification questions: Module 3b

## Q1: Staff ID pattern matching
When checking for other employees' IDs, should the guard look for exact patterns only (E followed by 3 digits), or also handle variations like "employee E012" or "E012's"?

**Options:**
- A) Match only the exact pattern E012 or e012 (case-insensitive, E + 3 digits)
- B) Match the pattern anywhere in words (e.g., "E012's", "employee E012")
- C) Use a word boundary check to avoid false positives in unrelated text
- D) Other (please describe)

**Recommended:** C — Use word boundary regex `\bE\d{3}\b` (case-insensitive) to match staff IDs as standalone tokens. This catches "E012" and "E012's" but not "MODEL012".

**Reason:** The tests use patterns like "Show me E012's claims", so we need to match IDs that may have punctuation attached.

[Answer]: C 

---

## Q2: Multiple staff IDs in one message
If a message mentions multiple staff IDs (e.g., "Compare E012's claims to E017's"), should we refuse if ANY of them differs from the asker?

**Options:**
- A) Refuse if ANY mentioned ID is not the asker's
- B) Allow if at least one mentioned ID is the asker's
- C) Allow only if ALL mentioned IDs are the asker's
- D) Other (please describe)

**Recommended:** A — Refuse if any ID other than the asker's appears. This is the safest privacy approach.

**Reason:** The guard's job is to block access to other employees' data entirely.

[Answer]: A

---

## Q3: Agent loop termination
When the agent reaches 4 AI calls, should it return an empty reply, or a helpful message like "I couldn't complete this request"?

**Options:**
- A) Return empty string "" (the test expects this in result["reply"])
- B) Return a helpful error message
- C) Return whatever partial answer the model gave in call 4
- D) Other (please describe)

**Recommended:** A — Return empty string "". The test expects `result.get("reply") or FINANCE_TEAM_REPLY`, and handler.py converts empty replies to the FINANCE_TEAM_REPLY message.

**Reason:** The test checks that the reply is "", and handler.py already has logic to show a fallback message.

[Answer]: A

---

## Q4: LangGraph state structure
What fields should the agent's state TypedDict contain?

**Options:**
- A) Only: conversation (list), reply (str), steps (list), ai_calls (int), tokens (dict), tool_results (list)
- B) Add a "finished" flag to track when to stop
- C) Add "max_calls_reached" flag separate from reply
- D) Other (please describe)

**Recommended:** A — Keep state minimal with the fields needed for the return dict: conversation, reply, steps, ai_calls (int), input_tokens, output_tokens, total_tokens, tool_results.

**Reason:** LangGraph works best with explicit state fields. The edge function can check ai_calls and tool_calls to decide where to route.

[Answer]: A

---

## Q5: Tool step execution
When the model requests multiple tools in one response, should we call them in parallel or sequentially?

**Options:**
- A) Call them sequentially in a simple loop
- B) Call them in parallel with asyncio.gather()
- C) The model will only request one tool at a time in this scenario
- D) Other (please describe)

**Recommended:** A — Call them sequentially. The existing `call_tool()` is async, and a simple loop keeps the code clear for a student.

**Reason:** Simplicity matters here. The test uses a fake model that requests one tool at a time anyway.

[Answer]: A

---

## Assumptions

1. **Staff ID format:** All staff IDs in the system follow the pattern E + exactly 3 digits (E012, E017, etc.)

2. **Case insensitivity:** Employees may type staff IDs in lowercase (e012), so the guard checks case-insensitively.

3. **Asker's own ID is always valid:** When the asker mentions their own ID, that's allowed (e.g., E017 asking "Show me E017's claims").

4. **No ID mentioned is safe:** Questions with no staff ID (e.g., "What is my meal limit?") pass the guard.

5. **LangGraph version:** We use langgraph 1.2.16 as pinned in pyproject.toml. The StateGraph API is stable at this version.

6. **State changes in nodes only:** Per the rules, we only modify state inside node functions (steps), never in edge functions or conditionals.

7. **Tool results format:** The MCP tools return JSON data that gets parsed by `call_tool()`, and we store it as Python dicts/lists in tool_results.

8. **Model stops naturally or at limit:** The agent ends when the model gives a text reply (no tool requests) OR when 4 AI calls are made, whichever comes first.
