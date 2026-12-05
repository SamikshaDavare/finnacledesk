# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill the body of the `call_gemini()` function (currently raises `NotImplementedError`).

**What stays the same:**
- All imports at the top
- `MODEL_NAME = "gemini-3.5-flash-lite"`
- `GeminiAPIError` class definition
- The `@traceable` decorator line above the function
- The function signature and docstring

**Changes needed:**
1. Create a Gemini client using the API key from environment
2. Wrap the API call in a retry decorator with exponential backoff
3. Measure the total duration including retries
4. Call `client.models.generate_content()` with model name, message, and system instruction
5. Extract the response text (or empty string if none)
6. Extract token counts from `usage_metadata`
7. Return a dict with `reply`, `usage_metadata`, and `duration`
8. Catch all exceptions after 3 attempts and raise `GeminiAPIError`

## Tests to Run

### Unit tests (fake Gemini)
```bash
uv run pytest tests/test_module1.py
```
Expected: All tests pass except the `@pytest.mark.live` test (which is skipped without RUN_LIVE=1).

### Integration test (real Gemini)
```bash
uv run ask.py "What is FinnacleDesk?" --as E012
```
Expected: JSON output with a reply and usage showing real token counts > 0.

### System check
```bash
uv run check.py
```
Expected: All 7 checks pass (Environment Settings, Chat Page, Employees Endpoint, Chat Endpoint, Gemini API, LangSmith Tracing, Handler Function).

## What We Will NOT Do

- Not modifying any other files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`)
- Not changing the locked test file `tests/test_module1.py`
- Not adding new dependencies to `pyproject.toml` (tenacity and google-genai are already there)
- Not creating additional helper functions (the implementation fits in one function)
- Not adding custom logging beyond what the existing logger provides
- Not validating or transforming the message_text or system_instruction (the caller handles that)

## Implementation Order

1. **Add retry decorator** to the function with tenacity's `@retry` using `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`

2. **Create timing wrapper** to capture start time before the retry logic and calculate duration after success

3. **Create Gemini client** inside the function with the API key

4. **Call generate_content** with the required parameters

5. **Extract response data** (text and usage_metadata)

6. **Return structured dict** with reply, usage_metadata, and duration

7. **Add exception handling** to convert any failure after 3 attempts into GeminiAPIError

This is a single unit of work: one function implementation with integrated retry logic and error handling.
