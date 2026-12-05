# Requirements - Module 1: Gemini Call Function

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send employee questions to Google's Gemini AI model and return the answer with accurate token counts. The function must retry failed calls to ensure reliability and report real token usage for cost tracking in LangSmith.

## Functional Requirements

### FR1: Gemini API Integration
Call the Gemini API using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with:
- `model=MODEL_NAME` ("gemini-3.5-flash-lite")
- `contents=message_text` (the employee's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (FinnacleDesk's role)

**Test:** `test_it_sends_the_question_and_the_instruction()` verifies the model, message, and system instruction are passed correctly.

### FR2: Token Count Reporting
Extract and return the real token counts from Gemini's response `usage_metadata`:
- `input_tokens` from `prompt_token_count`
- `output_tokens` from `candidates_token_count`
- `total_tokens` from `total_token_count`

Never estimate or calculate these values; they must come directly from Gemini's response for accurate cost tracking in LangSmith.

**Test:** `test_it_returns_the_real_token_counts()` verifies the counts are read from `usage_metadata`, not invented.

### FR3: Automatic Retry with Exponential Backoff
If a call fails, retry automatically:
- Maximum 3 attempts total (initial + 2 retries)
- Wait time grows exponentially: 1 second, then 2 seconds, then 4 seconds (using `wait_exponential(multiplier=1, min=1, max=4)`)
- Retry on all exceptions (network errors, rate limits, any RuntimeError)
- After 3 failed attempts, raise `GeminiAPIError` with a short error message

**Test:** `test_a_failure_is_retried()` verifies one failure is retried successfully. `test_it_gives_up_after_three_attempts()` verifies exactly 3 attempts are made before raising GeminiAPIError.

### FR4: Response Structure
Return a dictionary with:
- `reply`: the answer text from `response.text`, or `""` if empty or missing
- `usage_metadata`: dict with `input_tokens`, `output_tokens`, `total_tokens`
- `duration`: total seconds elapsed including all retry attempts and wait times

**Test:** `test_it_returns_the_answer()` checks the reply field. `test_it_reports_how_long_the_call_took()` checks the duration is a non-negative number.

## Guardrails

### G1: API Key Security
The API key is read from the `.env` file using `os.getenv("GEMINI_API_KEY")`. The key must never be:
- Printed to console or logs
- Written to any file (code, config, or documentation)
- Included in error messages or exceptions

**Enforcement:** Code uses `os.getenv()` only. The Finish stage runs a key-detection grep on staged files to verify no keys are committed.

**Test:** Manual verification during Finish stage using `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` (must find nothing).

### G2: LangSmith Tracing Preservation
The existing `@traceable` decorator above `call_gemini()` must remain unchanged. It automatically sends call metadata to LangSmith, including:
- Model name (from `metadata` parameter)
- Token counts (from `usage_metadata` in returned dict)
- Cost calculation (LangSmith reads token counts to calculate cost)

**Enforcement:** Only the function body is modified; the decorator line stays exactly as given.

**Test:** Visual inspection during code review. `uv run check.py` verifies LangSmith tracing is configured.

### G3: No Changes to Given Files
Only `gemini_client.py` function body changes. These files must not be modified:
- `handler.py`, `main.py`, `ask.py`, `check.py` (application files)
- `tests/test_module1.py` (locked test file)
- `pyproject.toml` library versions
- The imports, `MODEL_NAME`, `GeminiAPIError`, and `@traceable` line in `gemini_client.py`

**Enforcement:** Manual review before commit. Only `gemini_client.py` appears in `git status`.

**Test:** Manual verification during Finish stage - only `gemini_client.py` is staged for commit.

## Testing Strategy

**Unit tests** (`tests/test_module1.py`): Use a fake Gemini client to verify retry logic, token extraction, and error handling without consuming API quota. Run with `uv run pytest tests/test_module1.py`.

**Integration test** (`uv run ask.py`): Call the real Gemini API to verify end-to-end functionality, including actual token counts in the response.

**System check** (`uv run check.py`): Verify all endpoints work, Gemini responds, LangSmith is configured, and the handler returns expected fields.

**Success criteria** (all must pass):
1. All pytest tests pass (live test skipped without RUN_LIVE=1)
2. `ask.py "What is FinnacleDesk?" --as E012` prints a reply with real token counts > 0
3. All `check.py` validations pass
