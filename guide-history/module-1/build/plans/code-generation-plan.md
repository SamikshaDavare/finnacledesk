# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Set up the retry decorator
- [x] Add `@retry` decorator from tenacity above the inner implementation function
- [x] Configure `stop_after_attempt(3)` - maximum 3 attempts total
- [x] Configure `wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, 2s, 4s between retries
- [x] Add `reraise=True` so exceptions propagate after final failure

**Why:** The retry decorator automatically handles the retry logic with exponential backoff. By placing it on an inner function, we can measure the total duration including retries from the outer function.

### Step 2: Create timing and structure wrapper
- [x] Record `start_time = time.time()` at the beginning of `call_gemini()`
- [x] Define an inner function that will have the `@retry` decorator
- [x] Wrap the inner function call in a try-except block
- [x] Calculate `duration = time.time() - start_time` after the call completes or fails

**Why:** We need to measure the total time including all retry attempts and waits, so we start the timer before the retry logic begins.

### Step 3: Create Gemini client and call API
- [x] Inside the inner function, create `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Create `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`

**Why:** This matches the exact API structure specified in the rules. The client is created inside the retry function so each attempt gets a fresh client instance.

### Step 4: Extract response text
- [x] Get the response text using `response.text`
- [x] Handle empty or missing text by using `getattr(response, "text", "")` to return empty string if attribute is missing
- [x] Store in `reply_text` variable

**Why:** Gemini might return a response object without a text attribute in some cases. We use getattr with a default to safely handle this and return an empty string as specified.

### Step 5: Extract token counts from usage_metadata
- [x] Access `response.usage_metadata`
- [x] Extract `prompt_token_count` and map to `input_tokens`
- [x] Extract `candidates_token_count` and map to `output_tokens`
- [x] Extract `total_token_count` and map to `total_tokens`
- [x] Build dictionary: `{"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`

**Why:** LangSmith reads these exact field names from the returned dict to calculate costs. We must read Gemini's real counts, never estimate.

### Step 6: Return the result structure
- [x] After inner function succeeds, build return dict with three keys
- [x] Include `reply`: the extracted text
- [x] Include `usage_metadata`: the token counts dict
- [x] Include `duration`: the calculated elapsed time
- [x] Return this dict from `call_gemini()`

**Why:** This structure matches what the tests expect and what handler.py uses to build the response.

### Step 7: Add exception handling for final failure
- [x] Catch any exception after the retry decorator gives up (all 3 attempts failed)
- [x] Raise `GeminiAPIError` with a short message describing the failure
- [x] Ensure duration is still calculated even when raising the error

**Why:** After 3 failed attempts, we need to convert any exception into GeminiAPIError so handler.py can show a friendly error message to the employee.

### Step 8: Verify implementation
- [x] Read through the complete implementation to check all required elements are present
- [x] Verify the `@traceable` decorator line above `call_gemini()` was not changed
- [x] Verify all imports are already present (no new imports needed)
- [x] Verify the function signature and docstring remain unchanged

**Why:** Final check before testing to ensure we followed all the guardrails and didn't accidentally modify the given parts.
