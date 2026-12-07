# Requirements Verification Questions: Module 5

## Question 1: Token parsing strictness
When `check_token()` encounters a token with the right form but an invalid signature, should it:

A. Return `("invalid", "", "")` immediately after signature verification fails  
B. Parse the claim_id and decision first, then return `("invalid", claim_id, decision)` with the parsed values  
C. Return `("invalid", "", "")` and log the attempt as a potential attack  
D. Other (please describe)

**Recommended: A** — The docstring says return empty strings for claim_id and decision when outcome is "invalid". This keeps the interface simple and avoids treating unverified data as partially trustworthy.

[Answer]: A

## Question 2: Claim ID pattern validation
Should `check_token()` validate that claim IDs strictly match the pattern `EXP-` followed by digits (e.g., `EXP-0035`)?

A. Yes, reject any token where the claim_id part doesn't match `^EXP-\d+$`  
B. No, accept any non-empty string as a claim_id (the database lookup will catch invalid ones)  
C. Validate the pattern only if it's cheap, but don't add regex matching  
D. Other (please describe)

**Recommended: A** — The docstring explicitly states "claim IDs look like EXP-0035", which sets an expectation. Validating the pattern prevents malformed tokens from reaching the database layer.

[Answer]: A

## Question 3: Decision value validation
The docstring says decision must be "approve" or "reject". Should `check_token()`:

A. Reject tokens with any other value in the decision field  
B. Accept any non-empty string (the database schema or approvals.py will catch invalid ones)  
C. Accept "approve", "reject", and normalize variants like "Approve" or "APPROVE"  
D. Other (please describe)

**Recommended: A** — The docstring is explicit: "the decision is approve or reject". Case-sensitive validation matches the token format shown in the examples and keeps the contract clear.

[Answer]: A

## Question 4: Expiry timestamp validation
Should `check_token()` validate that the expiry timestamp is a reasonable value (e.g., not negative, not before Unix epoch)?

A. Yes, reject tokens where expires_at < 0 or expires_at is unreasonably far in the future  
B. No, accept any integer (if it's in the past it will be marked expired; future values are the caller's choice)  
C. Reject only if expires_at would cause overflow or other technical errors  
D. Other (please describe)

**Recommended: B** — The docstring says "the expiry is digits". A negative or very large timestamp will either be expired (if negative when compared to `now`) or will naturally expire later. No need to impose arbitrary limits.

[Answer]: B

## Question 5: Signature length validation
The signature is 64 hexadecimal characters. Should `check_token()`:

A. Require exactly 64 characters, rejecting tokens with shorter or longer signatures  
B. Accept any length and let the comparison fail naturally  
C. Pad or truncate signatures to 64 characters before comparison  
D. Other (please describe)

**Recommended: A** — HMAC-SHA256 produces exactly 32 bytes (64 hex characters). A different length means the token is malformed or the signature was truncated. Strict validation catches errors early.

[Answer]: A

## Assumptions

1. **The key is never empty**: `approvals.py` creates a 32-byte key on first use, so we can assume `key` passed to our functions is always 32 bytes and never None or empty.

2. **Token structure is fixed**: The four parts (claim_id, decision, expiry, signature) are always separated by exactly three dots. No escaping or encoding is needed for the first three parts because claim_ids follow `EXP-\d+`, decisions are "approve" or "reject", and expiry is an integer.

3. **Thread safety is handled by the caller**: `record_decision()` is called inside a transaction managed by `approvals.py` with `BEGIN IMMEDIATE`, so we don't need to add our own locking.

4. **The database schema is stable**: The `claims` table has `claim_id`, `status`, and `decided_by` columns, as shown in `claims_store.py` and used in `test_module5.py`.

5. **No logging in links.py**: The module says "never print, log or commit the key". Since `links.py` has no logging imports and the given code doesn't log anything, we won't add logging to these functions.
