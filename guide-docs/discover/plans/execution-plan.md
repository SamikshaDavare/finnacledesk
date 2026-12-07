# Module 5: Execution Plan

## Files to Change

### 1. `links.py` (modify)
Implement the four empty functions:
- `sign()` - HMAC-SHA256 computation
- `make_token()` - Token assembly
- `check_token()` - Token validation (form, signature, expiry)
- `record_decision()` - Guarded UPDATE for atomic decision recording

**Why this order:** The functions build on each other - `sign()` is used by `make_token()`, which is validated by `check_token()`. `record_decision()` is independent and can be implemented last.

## Tests to Write

No new test files needed. All tests exist in the locked file `tests/test_module5.py`:
- `test_the_signature_is_hmac_sha256_in_hex` - validates sign()
- `test_a_good_link_works` - validates make_token() and check_token() happy path
- `test_a_changed_letter_is_refused` - validates check_token() signature verification
- `test_a_link_signed_with_another_key_is_refused` - validates check_token() key mismatch
- `test_a_badly_formed_token_is_refused` - validates check_token() form validation
- `test_an_expired_link_is_refused` - validates check_token() expiry logic
- `test_the_first_click_records_the_decision` - validates record_decision() first click
- `test_a_second_click_changes_nothing` - validates record_decision() second click
- `test_a_claim_that_is_not_waiting_is_never_changed` - validates record_decision() status guard

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module5.py` - verify the four functions work
2. `uv run pytest` - verify no earlier tests broke
3. File RC-10 as E013 (if no claim is waiting): `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`
4. `uv run approvals.py list` - verify claim shows with links
5. `uv run approvals.py decide "<approve link>"` - verify decision records
6. Same command again - verify "already recorded" message
7. `uv run check.py` - verify code quality checks pass

## What We Will Not Do

- Change any file other than `links.py`
- Modify the locked test file `tests/test_module5.py`
- Add logging or output to the four functions
- Manage the secret key (handled by `approvals.py`)
- Implement web pages or routes (already exist in `approval_pages.py` and `approvals.py`)
- Create additional test files (all required tests exist)
