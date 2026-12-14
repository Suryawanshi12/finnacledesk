# Code Generation Plan: Module 5

## Implementation Steps

### Step 1: Import required modules
- [x] Add imports at the top of `links.py`: `import hmac`, `import hashlib`, `import re`

### Step 2: Implement `sign()` function
- [x] Use `hmac.new()` with `hashlib.sha256` to compute HMAC-SHA256 of the payload (UTF-8 bytes) with the key
- [x] Return the digest as lowercase hexadecimal using `.hexdigest()`

### Step 3: Implement `make_token()` function
- [x] Build the payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`

### Step 4: Implement `check_token()` function
- [x] Split the token by dots; if not exactly 4 parts, return `("invalid", "", "")`
- [x] Extract the four parts: `claim_id`, `decision`, `expiry_str`, `signature`
- [x] Validate claim_id format: use regex `^EXP-\d+$`; if no match, return invalid
- [x] Validate decision: must be exactly "approve" or "reject"; if not, return invalid
- [x] Validate expiry_str: must be all digits (use `.isdigit()` after checking non-empty); if not, return invalid
- [x] Validate signature: must be exactly 64 characters, all lowercase hex (`[0-9a-f]`); if not, return invalid
- [x] Recompute the expected signature: `expected = sign(f"{claim_id}.{decision}.{expiry_str}", key)`
- [x] Compare signatures using `hmac.compare_digest(signature, expected)`; if they don't match, return invalid
- [x] Convert `expiry_str` to integer and check if `now >= expiry`; if expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

### Step 5: Implement `record_decision()` function
- [x] Execute the guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` with parameters `(new_status, claim_id)`
- [x] Get the cursor from `conn.execute()` and check `cursor.rowcount`
- [x] Return `True` if `cursor.rowcount == 1`, otherwise `False`
- [x] Do not commit (the caller owns the transaction)

## Verification After Implementation

- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` and verify all tests (including earlier modules) pass
- [x] Run `uv run approvals.py list` and verify it shows a waiting claim with links
- [x] Run `uv run approvals.py decide "<approve_link>"` twice and verify first prints "Decision recorded: approved", second prints "Decision already recorded"
- [x] Run `uv run check.py` and verify all checks pass
