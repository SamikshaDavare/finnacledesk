# Module 5: Requirement Verification Questions

## Question 1: Token validation completeness
When checking a token's form, should we validate that the claim ID matches the pattern `EXP-\d+` exactly, or just check that it contains those characters somewhere?

**Options:**
- A. Validate exactly: claim ID must match `^EXP-\d+$` *(Recommended)*
- B. Allow any claim ID that starts with EXP- followed by digits
- C. Accept any claim ID as long as the other parts are valid
- D. Other (please describe)

**Why A is recommended:** The test file and the TOKEN_PATTERN in approvals.py both use `EXP-\d+` as the exact pattern, so we should enforce this strictly to prevent injection attacks where someone tries to use `EXP-123.malicious.payload` as a claim ID.

[Answer]: A

---

## Question 2: Expiry timestamp edge case
When the current time equals the expiry timestamp exactly (now == expires_at), should the link be considered expired or still valid?

**Options:**
- A. Expired (now >= expires_at) *(Recommended)*
- B. Still valid (now > expires_at)
- C. Other (please describe)

**Why A is recommended:** The test `test_an_expired_link_is_refused` explicitly checks that `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, meaning when now equals expiry, it should be expired. This is also the safer default for security.

[Answer]: A

---

## Question 3: Empty or whitespace-only tokens
Should `check_token` handle None, empty strings, or whitespace-only strings gracefully?

**Options:**
- A. Yes, return ("invalid", "", "") for None, empty, or whitespace *(Recommended)*
- B. Let it raise an exception
- C. Only handle empty string, not None
- D. Other (please describe)

**Why A is recommended:** The test `test_a_badly_formed_token_is_refused` includes an empty string test, and approvals.py calls `(token or "").strip()` before passing it to links.check_token(), suggesting we should handle edge cases gracefully.

[Answer]: A

---

## Question 4: Database transaction isolation
Should `record_decision()` validate that the claim exists before attempting the UPDATE, or just let the guarded UPDATE return 0 rows if the claim doesn't exist?

**Options:**
- A. Just use the guarded UPDATE; rowcount=0 means either already decided or doesn't exist *(Recommended)*
- B. Check if the claim exists first, then do the guarded UPDATE
- C. Other (please describe)

**Why A is recommended:** The requirement says "one guarded UPDATE" with no mention of a separate read. The function returns a boolean indicating if this was the first click, and returning False for a non-existent claim is correct behavior. Simpler code with fewer queries is safer for race conditions.

[Answer]: A

---

## Question 5: Signature comparison timing
The rules say to use `hmac.compare_digest` to prevent timing attacks. Should we also validate the signature length before comparing, or rely on compare_digest alone?

**Options:**
- A. Check length first (must be exactly 64 hex chars), then use compare_digest *(Recommended)*
- B. Use compare_digest directly without length check
- C. Other (please describe)

**Why A is recommended:** Validating the signature is 64 hex characters is part of checking the token's form (per check_token's docstring: "the signature is 64 hex characters"). This catches malformed tokens early before we even compute the expected signature.

[Answer]: A

---

## Assumptions

1. **Character encoding:** All strings in tokens are UTF-8 encoded for HMAC computation (as stated in sign's docstring).

2. **Decision values:** Only "approve" and "reject" are valid decision values (from the TOKEN_PATTERN and DECISIONS dict in approvals.py).

3. **Status values:** `record_decision` sets `decided_by` to the literal string "manager" (as seen in the test: `decided_by FROM claims` expects "manager").

4. **No logging or output:** The four functions in links.py produce no output, logging, or side effects other than the database UPDATE in record_decision.

5. **Thread safety:** The guarded UPDATE in record_decision provides atomicity for concurrent clicks, relying on SQLite's transaction handling (approvals.py uses IMMEDIATE transactions).
