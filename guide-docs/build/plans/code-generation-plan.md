# Module 5: Code Generation Plan

## Implementation Steps

### Step 1: Import required modules
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py` for pattern matching

**Why:** These are the standard library modules needed for HMAC-SHA256 signatures and token validation.

### Step 2: Implement sign() function
- [x] Encode the payload string as UTF-8 bytes
- [x] Use `hmac.new()` with the key, payload bytes, and `hashlib.sha256` as the digest
- [x] Call `.hexdigest()` to get the hex string (automatically lowercase)
- [x] Return the 64-character hex string

**Why:** This is the foundation for all token security. HMAC-SHA256 creates a signature that proves the token came from someone with the secret key.

### Step 3: Implement make_token() function
- [x] Join claim_id, decision, and expires_at with dots: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign()` with this payload and the key
- [x] Append the signature as the fourth part: `f"{payload}.{signature}"`
- [x] Return the complete token

**Why:** The token structure is defined by the contract - three parts of data plus the signature that proves they haven't been tampered with.

### Step 4: Implement check_token() function - Part A (Form validation)
- [x] Handle edge cases: if token is None or empty after strip, return `("invalid", "", "")`
- [x] Split the token by dots: `parts = token.strip().split(".")`
- [x] Check there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract: `claim_id, decision, expiry_str, signature = parts`
- [x] Validate claim_id matches `^EXP-\d+$` using `re.fullmatch(r'EXP-\d+', claim_id)`
- [x] Validate decision is either "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits using `re.fullmatch(r'\d{1,12}', expiry_str)`
- [x] Validate signature is exactly 64 hex characters using `re.fullmatch(r'[0-9a-f]{64}', signature)`
- [x] If any validation fails, return `("invalid", "", "")`

**Why:** We validate the form first to catch obviously malformed tokens before doing any crypto work. This protects against injection attacks and malformed data.

### Step 5: Implement check_token() function - Part B (Signature verification)
- [x] Reconstruct the payload: `payload = f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute the expected signature: `expected_sig = sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(signature, expected_sig)`
- [x] If they don't match, return `("invalid", "", "")`

**Why:** We use `compare_digest` instead of `==` to prevent timing attacks - an attacker can't learn how close their forged signature is by measuring how long the comparison takes.

### Step 6: Implement check_token() function - Part C (Expiry check)
- [x] Convert expiry_str to int: `expires_at = int(expiry_str)`
- [x] Check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

**Why:** Even a valid signature means nothing if the link has expired. We return the claim_id and decision even for expired links so the caller can show helpful error messages.

### Step 7: Implement record_decision() function
- [x] Execute the guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?", (new_status, "manager", claim_id, "manager_review"))`
- [x] Get the row count: `rowcount = cursor.rowcount`
- [x] Return `True` if `rowcount == 1`, else `False`

**Why:** This single UPDATE is atomic - only one concurrent click can change the status from 'manager_review' to the new status. The WHERE clause with `status = 'manager_review'` is what makes it "first click wins." The rowcount tells us if we won the race.

### Step 8: Remove NotImplementedError placeholders
- [x] Delete the `raise NotImplementedError(...)` lines from all four functions

**Why:** Clean up the placeholder code after implementing each function.

## Verification After Implementation

After completing all steps, verify:
- [x] All functions have implementations (no NotImplementedError remaining)
- [x] `hmac.compare_digest` is used (never `==` for signature comparison)
- [x] `record_decision` has no COMMIT statement
- [x] No print, log, or key exposure in any function
