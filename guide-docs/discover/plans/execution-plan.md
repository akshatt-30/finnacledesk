# Execution Plan - Module 3a

## Files to Add or Change

### 1. `finnacle_mcp_server/server.py`
**Change type:** Add new tool function

**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. The new code includes:
- An empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` to enforce no parameters
- The `@mcp.tool()` decorated function `get_my_expense_claims(ctx: Context)`
- Logic to read `asker_id` from `ctx.request_context.meta` and raise an error if missing
- CSV reading code to load `data/expense_claims.csv` and filter by `employee_id`
- Sorting by `submitted_on` descending (newest first)
- Return JSON with eight fields per claim

**Why this file:** The MCP server in `server.py` is where all tools are defined. The existing `search_handbook` tool shows the pattern to follow.

## Tests to Write

No new test files. The locked test file `tests/test_module3a.py` already contains all required tests:
- `test_the_tool_exists` - verifies the tool is registered
- `test_an_employee_sees_only_their_own_claims` - verifies E017 gets only EXP-0033
- `test_claims_come_newest_first` - verifies E012 gets EXP-0031 then EXP-0027
- `test_each_claim_has_the_described_fields` - verifies all eight fields are present
- `test_the_tool_takes_no_inputs` - verifies the input schema is empty
- `test_a_call_with_no_asker_is_refused` - verifies error when `_meta` has no asker
- `test_an_unknown_employee_gets_no_claims` - verifies E999 gets empty list

These tests will run with `uv run pytest tests/test_module3a.py`.

## What Will Not Be Done

- **No changes to `mcp_runtime.py`**: It already passes `asker_id` in the request's `_meta`. We use it as-is.
- **No changes to data files**: `expense_claims.csv` and `employees.csv` are given test data.
- **No changes to the locked test file**: `tests/test_module3a.py` is locked.
- **No validation at server startup**: The tool will read the CSV when first called, not at startup, matching the pattern of `search_handbook`.
- **No caching of CSV data**: Each tool call reads the file fresh. For this classroom module with six claims, performance is not a concern.
- **No new test files**: The existing tests are complete.

## Work Summary

One unit of work: Add the `get_my_expense_claims` tool to `server.py`. The implementation follows the existing pattern of `search_handbook` for consistency. After implementation, run the existing tests to verify all requirements.

