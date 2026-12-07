# Module 5: Requirements

## Goal
Implement four functions in `links.py` that enable secure manager approval links with cryptographic signatures and atomic "first click wins" behavior. These functions prevent link forgery and ensure concurrent clicks do not create conflicting decisions.

## Functional Requirements

### FR1: Cryptographic Signature (sign function)
Compute an HMAC-SHA256 signature of a payload string using a secret key, returning 64 lowercase hexadecimal characters.

**How tested:** `test_the_signature_is_hmac_sha256_in_hex` verifies the signature matches expected HMAC-SHA256 output, that different inputs/keys produce different signatures, and that output is 64 hex characters.

### FR2: Token Generation (make_token function)
Create a token in the form `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**How tested:** `test_a_good_link_works` verifies the token has the correct structure (four dot-separated parts starting with claim ID and decision) and passes validation.

### FR3: Token Validation (check_token function)
Validate a token's structure, signature, and expiry. Return a tuple `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired".

**Validation rules:**
- Claim ID must match pattern `EXP-\d+` exactly
- Decision must be "approve" or "reject"
- Expiry must be digits only (1-12 digits)
- Signature must be exactly 64 hexadecimal characters
- Signature must match the HMAC-SHA256 of the first three parts (compared with `hmac.compare_digest`, never `==`)
- Token is "expired" when `now >= expires_at`
- Empty, None, or whitespace-only inputs return ("invalid", "", "")

**How tested:** 
- `test_a_changed_letter_is_refused` verifies any character change causes "invalid"
- `test_a_link_signed_with_another_key_is_refused` verifies wrong key causes "invalid"
- `test_a_badly_formed_token_is_refused` verifies malformed tokens return "invalid"
- `test_an_expired_link_is_refused` verifies expiry logic (including now == expires_at)

### FR4: Atomic Decision Recording (record_decision function)
Record the manager's decision using one guarded UPDATE that only succeeds if the claim status is still 'manager_review'. Return True if this was the first click (rowcount == 1), False otherwise.

**SQL pattern:** `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`

**How tested:**
- `test_the_first_click_records_the_decision` verifies first click sets status and decided_by
- `test_a_second_click_changes_nothing` verifies second click returns False and changes nothing
- `test_a_claim_that_is_not_waiting_is_never_changed` verifies non-waiting claims are unchanged

## Guardrails

### G1: Prevent Timing Attacks
**What must never happen:** An attacker learns how much of a forged signature is correct by measuring response time.

**How code enforces it:** `check_token` uses `hmac.compare_digest()` for signature comparison, which takes constant time regardless of how many characters match, preventing timing side-channel attacks.

### G2: Prevent Double-Decision Race Condition
**What must never happen:** Two simultaneous clicks both record their decisions, leaving the claim in an inconsistent state.

**How code enforces it:** `record_decision` uses a single guarded UPDATE with `status = 'manager_review'` in the WHERE clause. The database's atomic operation ensures only one UPDATE succeeds when rowcount becomes 1; the other gets rowcount 0. No separate read-then-write that could both pass the read.

### G3: No Transaction Commitment
**What must never happen:** `record_decision` commits the transaction, breaking the caller's transaction control.

**How code enforces it:** `record_decision` performs only the UPDATE query with no COMMIT statement. `approvals.py` owns the transaction, calling BEGIN IMMEDIATE before record_decision and COMMIT/ROLLBACK after.

### G4: Never Expose the Secret Key
**What must never happen:** The secret key appears in logs, output, exceptions, or is committed to version control.

**How code enforces it:** None of the four functions print, log, or return the key. The key is a parameter passed in by `approvals.py`, which never logs it. The key file `data/approval.key` is already in `.gitignore`.

## Out of Scope
- Key generation or management (handled by `approvals.py`)
- Web pages or routes (already in `approval_pages.py`)
- Link expiry storage or checking against database (handled by `approvals.py`)
- Filing claims for testing (done manually via `ask.py` as needed)
