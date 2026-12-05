# Requirement Verification Questions - Module 1

## Question 1: Error handling scope
When a Gemini API call fails, should we retry on **all exceptions** or only on specific network/rate-limit errors?

**Options:**
- A. Retry on all exceptions (RuntimeError, network errors, rate limits, etc.)
- B. Only retry on network-related errors (503, timeouts, connection errors)
- C. Only retry on rate-limit errors (429, "overloaded" messages)
- D. Other (please describe)

**Recommended:** A - The tests show retrying on RuntimeError, and we want reliability. Retrying on all errors gives the best chance of success when Gemini is temporarily unavailable.

**[Answer]:** A

---

## Question 2: Response text handling
If Gemini returns a response but the `text` attribute is empty or missing, what should we return?

**Options:**
- A. Return an empty string "" for the reply field
- B. Raise GeminiAPIError("No response text")
- C. Return a default message like "No response available"
- D. Other (please describe)

**Recommended:** A - The docstring says `reply: the answer's text ("" if there is none)`, so an empty string matches the specification and lets the caller decide how to handle it.

**[Answer]:** A

---

## Question 3: Duration measurement
Should the `duration` field include only the successful call's time, or the total time including all retries?

**Options:**
- A. Total time including all retry attempts and waits
- B. Only the final successful call's duration
- C. Average time per attempt
- D. Other (please describe)

**Recommended:** A - The docstring says "the seconds the call took, including any retries", so we measure from the start of the first attempt to the end of the successful one.

**[Answer]:** A

---

## Question 4: Retry wait times
The rules specify `wait_exponential(multiplier=1, min=1, max=4)`. Should we use these exact values?

**Options:**
- A. Use exactly: multiplier=1, min=1, max=4
- B. Adjust for faster retries (min=0.5, max=2)
- C. Adjust for more cautious retries (min=2, max=8)
- D. Other (please describe)

**Recommended:** A - The rules are explicit about these values, and they give reasonable wait times: 1 second, then 2, then 4 (capped at max).

**[Answer]:** A

---

## Assumptions

1. **API key validation:** We assume the GEMINI_API_KEY is valid if present. We don't pre-validate the key format; Gemini will error if it's invalid.

2. **LangSmith integration:** The existing `@traceable` decorator handles LangSmith reporting automatically. We only need to return the correct dict structure with `usage_metadata`.

3. **Thread safety:** We assume `call_gemini()` is called from a single-threaded context (FastAPI request handler) and doesn't need explicit locking.

4. **Logging:** The existing logger is configured, so we can log retry attempts and final outcomes at INFO level.

5. **Empty message handling:** We assume `handler.py` already validates that message_text is not empty, so we don't need to check that in `call_gemini()`.

6. **System instruction format:** We assume the system_instruction string is always provided by the caller (even if empty), so we don't need None-checking.
