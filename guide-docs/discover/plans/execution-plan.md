# Execution Plan: Module 5

## Files to change

### 1. `links.py`
Fill in the four empty functions with their implementations:
- `sign()`: compute HMAC-SHA256 signature
- `make_token()`: assemble the four-part token string
- `check_token()`: validate token structure, signature, and expiry
- `record_decision()`: execute the guarded UPDATE statement

**Why this order:** `sign()` is used by `make_token()`, and both are used by `check_token()`. All three are needed before `record_decision()` can be tested in context.

## Tests to run

### During development
1. `uv run pytest tests/test_module5.py -v` — the 10 locked tests that define the contract
2. `uv run pytest` — all tests from earlier modules must still pass

### After implementation
3. `uv run approvals.py list` — verify a claim is waiting with Approve and Reject links
4. `uv run approvals.py decide "<approve link>"` — record the first decision
5. Same command again — verify "Decision already recorded" response
6. `uv run check.py` — lint and style checks

## What we will not do

- **Not changing the given files**: `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` are locked
- **Not creating new tables or schema**: the `claims` table already has the columns we need
- **Not managing the key**: `approvals.py` creates and loads `data/approval.key`
- **Not adding web endpoints**: the `/manager` and `/approve` routes already exist
- **Not adding logging**: the functions stay silent; `approvals.py` handles logging
- **Not validating beyond the token**: `check_token()` doesn't query the database; `approvals.py` does that
- **Not handling network or parsing errors**: the functions assume well-formed inputs from `approvals.py`

## Implementation notes

- Use `hmac.compare_digest()` for signature comparison to prevent timing attacks
- The guarded UPDATE is `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- Return the cursor's `rowcount` as a boolean: `True` if 1 row changed, `False` if 0
- No `conn.commit()` in `record_decision()`; the caller owns the transaction
