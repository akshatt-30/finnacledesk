# Requirements: Module 5 — Signed Links and First Click Wins

## Goal
Implement four functions in `links.py` that allow the manager to approve or reject expense claims through secure, tamper-proof links. Each link can only be used once: the first decision is recorded, and any subsequent clicks change nothing.

## Functional Requirements

### FR1: Generate HMAC-SHA256 signatures
`sign(payload, key)` creates a signature for a given payload string using HMAC-SHA256 with a secret key, returning exactly 64 lowercase hexadecimal characters.

**Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature matches the expected HMAC-SHA256 output, produces different results for different payloads or keys, and contains only hex characters.

### FR2: Create signed tokens
`make_token(claim_id, decision, expires_at, key)` assembles a token in the format `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**Test:** `test_a_good_link_works()` checks the token has the correct structure (four parts separated by three dots) and can be verified successfully.

### FR3: Validate token structure and signature
`check_token(token, key, now)` parses a token and returns `(outcome, claim_id, decision)` where:
- `outcome` is "invalid" if the token has the wrong form (must be `EXP-\d+`, then "approve" or "reject", then digits, then exactly 64 hex characters), or if the signature doesn't match
- `outcome` is "expired" if `now` is at or after the expiry timestamp
- `outcome` is "ok" if the token is well-formed, the signature matches, and it hasn't expired
- For "invalid", `claim_id` and `decision` are empty strings; for "expired" and "ok", they contain the parsed values

**Test:** `test_a_changed_letter_is_refused()` verifies that altering any part of a valid token makes it invalid. `test_a_link_signed_with_another_key_is_refused()` and `test_a_badly_formed_token_is_refused()` check signature and format validation. `test_an_expired_link_is_refused()` confirms expired tokens are rejected.

### FR4: Record decisions exactly once
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` and sets `decided_by` to "manager", but only if the claim's current status is "manager_review". It returns `True` if the update changed a row (this was the first click), or `False` if no row was changed (someone already decided). It doesn't commit the transaction.

**Test:** `test_the_first_click_records_the_decision()` verifies the first call records the decision. `test_a_second_click_changes_nothing()` confirms a second call with a different decision returns `False` and leaves the original decision unchanged. `test_a_claim_that_is_not_waiting_is_never_changed()` checks that claims not in "manager_review" status are never modified.

## Guardrails

### G1: Signatures prevent tampering
Every token carries an HMAC-SHA256 signature computed over `claim_id.decision.expires_at` using a secret key stored in `data/approval.key`. Changing any part of a token—the claim ID, the decision, the expiry time, or even a single character—invalidates the signature, and `check_token()` returns "invalid". This prevents an attacker from altering an Approve link to Reject, or from using a link meant for one claim on a different claim.

**How code enforces it:** `check_token()` reconstructs the payload from the token's first three parts, computes the expected signature using `sign()`, and compares it to the token's signature using `hmac.compare_digest()`. This constant-time comparison prevents timing attacks that could reveal how much of a forged signature was correct. Only if the signatures match exactly does `check_token()` return "ok" or "expired".

### G2: Only the first decision counts
Once a manager clicks Approve or Reject and presses Confirm, that decision is recorded in the database. If the manager (or anyone else) clicks the same link again, or clicks the opposite link, nothing changes. Even if two clicks arrive at exactly the same moment, only one will succeed.

**How code enforces it:** `record_decision()` uses a single guarded SQL UPDATE statement:
```sql
UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'
```
The WHERE clause includes `status = 'manager_review'`, so the update only changes a row if the claim is still waiting. The function checks the cursor's row count: 1 means this click was first; 0 means someone already decided. Because this happens in a single atomic UPDATE with no prior read, two simultaneous clicks cannot both see "manager_review" and both write.

### G3: The secret key never leaks
The signing key in `data/approval.key` is created by `approvals.py` as a 32-byte random value with owner-only permissions (mode 0o600). It is never printed, logged, or committed to version control. The file is already listed in `.gitignore`.

**How code enforces it:** The four functions in `links.py` receive the key as a parameter and use it only for signing or verification. They never store it, print it, or write it anywhere. `approvals.py` loads the key once per operation and passes it in; `links.py` treats it as opaque bytes.

## Out of Scope
- Creating or managing the secret key (handled by `approvals.py`)
- Storing approval requests and their expiry times (handled by `approvals.py`)
- Web pages and routes for the manager (handled by `approval_pages.py`)
- Filing claims or marking them for manager review (Module 4)
- Testing from the browser or through the FastAPI server (the success criteria use terminal commands and pytest)
