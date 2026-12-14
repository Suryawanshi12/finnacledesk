# Requirement Verification Questions: Module 5

## Question 1: Token format validation strictness
When checking a token's form, should we accept any claim ID that starts with "EXP-" followed by digits (e.g., "EXP-10", "EXP-00035"), or should we enforce a specific digit count?

**Options:**
- A. Accept any "EXP-" followed by one or more digits (flexible for growth)
- B. Enforce exactly 4 digits after "EXP-" (match the pattern seen in tests)
- C. Accept "EXP-" followed by 1-5 digits (reasonable range)
- D. Other (please describe)

**Recommended:** A — The docstring says claim IDs "look like EXP-0035" but doesn't mandate a fixed width; the test uses both "EXP-0035" and other IDs, suggesting flexibility is safer.

[Answer]: — The docstring says claim IDs "look like EXP-0035" but doesn't mandate a fixed width; the test uses both "EXP-0035" and other IDs, suggesting flexibility is safer

---

## Question 2: Expiry timestamp validation
Should we validate that the expiry timestamp is a reasonable value (e.g., not negative, not absurdly far in the future), or just check it's a valid integer?

**Options:**
- A. Accept any integer (even negative or huge values) as long as it's digits
- B. Reject negative timestamps but accept any positive value
- C. Validate it's a reasonable Unix timestamp (e.g., between 1970 and 2100)
- D. Other (please describe)

**Recommended:** A — The docstring only requires "digits"; stricter validation could reject legitimate edge cases in tests or future use, and approvals.py already validates expiry against stored values.

[Answer]: A : Accept any integer timestamp if it contains valid digits. Do not introduce additional range restrictions. A link is expired at or after its expiry timestamp.

---

## Question 3: Signature comparison when token is malformed
If a token has the wrong number of parts (e.g., only 3 parts instead of 4), should we still attempt to compute and compare a signature, or immediately return "invalid"?

**Options:**
- A. Immediately return "invalid" without computing a signature (faster, clearer)
- B. Try to handle it gracefully and compute what we can (more defensive)
- C. Compute a dummy signature and compare anyway (constant-time even for bad input)
- D. Other (please describe)

**Recommended:** A — If the token doesn't have 4 parts, there's no signature to compare; returning immediately is clearer and the rule about timing only applies to signature comparison itself, not form validation.

[Answer]:A

Immediately return invalid if the token does not contain exactly four parts. Validate the token format and signature before checking expiry. The signature must cover the first three parts joined by dots (claim_id.decision.expiry) and must be compared using hmac.compare_digest(), never ==.

---

## Assumptions

1. **Token parts are separated by exactly one dot each:** The token format is `claim_id.decision.expiry.signature` with single dots as separators, no escaping or special cases.

2. **Decision values are exactly "approve" or "reject":** These are the only two valid decision values, all lowercase, no variations.

3. **The signature is always lowercase hexadecimal:** The docstring specifies "lower-case hexadecimal characters," so uppercase hex should be rejected.

4. **Empty or whitespace-only tokens are invalid:** These don't match the required format and should return "invalid".

5. **record_decision() receives a valid claim_id:** The function is only called after check_token() succeeds, so we don't need to validate the claim_id format again.

6. **The database connection in record_decision() is already open:** We use it directly without opening or closing it; transaction management is the caller's responsibility.
