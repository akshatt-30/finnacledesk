# Code Generation Plan: Module 5

## Step 1: Import the required modules
- [x] Add `import hmac` and `import hashlib` at the top of `links.py`
- [x] Add `import re` for token pattern validation

## Step 2: Implement `sign(payload, key)`
- [x] Encode the payload string as UTF-8 bytes
- [x] Create an HMAC object using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Get the digest as hexadecimal string using `.hexdigest()`
- [x] Return the 64-character lowercase hex string

## Step 3: Implement `make_token(claim_id, decision, expires_at, key)`
- [x] Build the payload by joining the three parts: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the full token: `f"{payload}.{signature}"`

## Step 4: Implement `check_token(token, key, now)` — Part A: validate structure
- [x] Check if token is None or empty, return `("invalid", "", "")` if so
- [x] Split the token by "." and check for exactly 4 parts, return `("invalid", "", "")` if not
- [x] Extract the four parts: `claim_id`, `decision`, `expiry_str`, `provided_signature`
- [x] Validate claim_id matches pattern `^EXP-\d+$` using regex, return `("invalid", "", "")` if not
- [x] Validate decision is exactly "approve" or "reject", return `("invalid", "", "")` if not
- [x] Validate expiry_str contains only digits, return `("invalid", "", "")` if not
- [x] Validate provided_signature is exactly 64 characters and all are hexadecimal [0-9a-f], return `("invalid", "", "")` if not

## Step 5: Implement `check_token(token, key, now)` — Part B: verify signature
- [x] Convert expiry_str to integer `expires_at`
- [x] Reconstruct the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Compute the expected signature using `sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(provided_signature, expected_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`

## Step 6: Implement `check_token(token, key, now)` — Part C: check expiry
- [x] Compare `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 7: Implement `record_decision(conn, claim_id, new_status)`
- [x] Execute the guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Get the cursor object from `conn.execute()`
- [x] Check `cursor.rowcount`: return `True` if it equals 1, `False` if it equals 0

## Step 8: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py -v` and confirm all 10 tests pass
- [x] Run `uv run pytest` and confirm all tests from earlier modules still pass
- [x] Run `uv run approvals.py list` and verify output shows a waiting claim
- [x] Run `uv run approvals.py decide "<approve link>"` and verify "Decision recorded: approved"
- [x] Run the same decide command again and verify "Decision already recorded"
- [x] Run `uv run check.py` and confirm all checks pass
