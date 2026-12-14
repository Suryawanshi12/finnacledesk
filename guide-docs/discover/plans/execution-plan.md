# Execution Plan: Module 5

## Files to Change

### `links.py` (modify)
Fill in four empty functions:

1. **`sign(payload: str, key: bytes) -> str`**  
   Compute HMAC-SHA256 of the payload (UTF-8 encoded) using the key, and return it as 64 lowercase hexadecimal characters.

2. **`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**  
   Build the payload `claim_id.decision.expires_at`, compute its signature using `sign()`, and return `payload.signature`.

3. **`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**  
   Split the token into four parts. Validate the form: claim ID matches `EXP-\d+`, decision is "approve" or "reject", expiry is all digits, signature is 64 lowercase hex. Recompute the signature of the first three parts and compare with `hmac.compare_digest()`. If invalid, return `("invalid", "", "")`. If valid but `now >= expiry`, return `("expired", claim_id, decision)`. Otherwise return `("ok", claim_id, decision)`.

4. **`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**  
   Execute `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` with parameters `(new_status, claim_id)`. Return `True` if `cursor.rowcount == 1` (this click was first), `False` otherwise. Don't commit.

## Tests to Run

1. **`uv run pytest tests/test_module5.py`** — The locked tests for this module. These test all four functions directly with known inputs.

2. **`uv run pytest`** — All tests, including earlier modules, to ensure nothing broke.

3. **`uv run approvals.py list`** — Show waiting claims with their Approve and Reject links (integration test: uses `make_token()` through `approvals.py`).

4. **`uv run approvals.py decide "<link>"`** — Record a decision and verify it prints "Decision recorded: approved". Run again and verify "Decision already recorded" (integration test: uses `check_token()` and `record_decision()` through `approvals.py`).

5. **`uv run check.py`** — Project-wide checks (style, imports, etc.).

## What We Will Not Do

- Change any file other than `links.py`
- Modify `tests/test_module5.py` (it's locked)
- Add logging, error handling, or transaction management to the four functions
- Create new web pages or command-line tools (they're given)
- Add extra validation beyond what the docstrings specify
