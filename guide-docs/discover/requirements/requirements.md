# Requirements: Module 5 — Signed Links and First Click Wins

## Goal

Fill in four functions in `links.py` to create and validate signed approval links for the manager, and record decisions exactly once. A link cannot be forged or altered, and only the first click counts when a manager approves or rejects a claim.

## Functional Requirements

### FR1: Sign a payload with HMAC-SHA256
The `sign()` function takes a payload string and a secret key, and returns the HMAC-SHA256 signature as 64 lowercase hexadecimal characters.

**How it will be tested:** Call `sign()` with known inputs and verify the output matches the expected HMAC-SHA256 hex string. Verify that different payloads or keys produce different signatures.

### FR2: Create a signed token
The `make_token()` function takes a claim ID, decision ("approve" or "reject"), expiry timestamp (seconds since 1970, UTC), and secret key. It returns a token in the format `claim_id.decision.expiry.signature` where the signature is the HMAC-SHA256 (hex) of the first three parts joined by dots.

**How it will be tested:** Call `make_token()` with known inputs and verify the token has four dot-separated parts with the correct values and a valid signature.

### FR3: Validate a token
The `check_token()` function takes a token, secret key, and current timestamp. It returns a tuple `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired":

- **"invalid"**: The token doesn't have exactly four parts; the claim ID doesn't match "EXP-" followed by one or more digits; the decision isn't "approve" or "reject"; the expiry isn't all digits; the signature isn't 64 lowercase hex characters; or the signature doesn't match the payload. Returns `("invalid", "", "")`.
- **"expired"**: The token is well-formed and correctly signed, but the current timestamp is at or after the expiry. Returns `("expired", claim_id, decision)`.
- **"ok"**: The token is well-formed, correctly signed, and not expired. Returns `("ok", claim_id, decision)`.

**How it will be tested:** Create valid tokens and verify they return "ok". Change one character and verify "invalid". Use an expiry in the past and verify "expired". Try malformed tokens (wrong number of parts, bad claim ID format, uppercase hex) and verify "invalid".

### FR4: Record the decision exactly once
The `record_decision()` function takes a database connection, claim ID, and new status ("approved" or "rejected"). It updates the claim's status to the new status and sets `decided_by` to "manager", but only if the claim's status is still "manager_review". It returns `True` if the update changed a row (this click was first), or `False` if no row was changed (someone already decided). The function doesn't commit; the caller manages the transaction.

**How it will be tested:** Create a claim with status "manager_review", call `record_decision()`, verify it returns `True` and the status changed. Call it again with a different status, verify it returns `False` and nothing changed. Try it on a claim with a different status, verify it returns `False`.

## Guardrails

**G1: Links cannot be forged or altered**  
Every token includes an HMAC-SHA256 signature covering the claim ID, decision, and expiry. Changing any character in the token breaks the signature. The signature is computed with a secret key (32 random bytes in `data/approval.key`) that only the desk holds. Signatures are compared with `hmac.compare_digest()`, never `==`, so the comparison time doesn't reveal how much of a forged signature matched.

**Code enforcement:** `check_token()` recomputes the signature from the first three parts and compares it to the fourth part using `hmac.compare_digest()`. If they don't match, the outcome is "invalid".

**G2: Only the first decision counts**  
If a manager clicks Approve twice, or Approve then Reject, or two managers click at the same moment, only the first click records a decision. The others change nothing.

**Code enforcement:** `record_decision()` uses a single guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The WHERE clause includes the original status, so the UPDATE only succeeds if the claim is still waiting. The row count tells us whether a row changed: 1 means this was the first click; 0 means someone already decided. No separate read-then-write; the database's atomicity guarantees that two simultaneous clicks cannot both succeed.

## What We Will Not Do

- Change any file other than `links.py`
- Add validation beyond what the docstrings specify (e.g., restricting claim ID digit count, checking timestamp ranges)
- Add logging, error messages, or commit/rollback logic to these functions
- Change the token format or signature algorithm
- Build a web UI or command-line tool (those are given)
