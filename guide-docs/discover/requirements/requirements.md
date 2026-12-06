# Requirements - Module 3a: Employee Expense Claims Tool

## Goal

Add a tool to the MCP server that returns an employee's own expense claims. The tool enforces data privacy: an employee can only see their own claims, never another employee's claims, even if the AI model is prompted to request them.

## Functional Requirements

### FR1: Return claims for the authenticated employee only
The tool returns all expense claims for the employee identified in the request's `_meta.asker_id`, sorted newest first by `submitted_on` date. Unknown employee IDs return an empty list.

**Test:** Call the tool as E017 and verify it returns only EXP-0033. Call it as E012 and verify it returns EXP-0031 and EXP-0027 in that order. Call it as E999 (unknown employee) and verify it returns an empty list.

### FR2: Accept no inputs from the AI model
The tool has no input parameters. The AI model cannot supply an employee ID in the tool's arguments. This prevents prompt injection attacks where a user tricks the model into requesting another employee's data.

**Test:** Inspect the tool's JSON schema and verify the `properties` object is empty or absent.

### FR3: Return eight fields per claim
Each claim includes: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, and `submitted_on`. Dates are in YYYY-MM-DD format. Amounts are integers in rupees.

**Test:** Call the tool as E017 and verify the returned claim has all eight fields with correct values: `{"claim_id": "EXP-0033", "employee_id": "E017", "expense_date": "2026-12-07", "vendor": "The Bay Leaf", "category": "client_entertainment", "amount": 4200, "status": "pending", "submitted_on": "2026-12-08"}`.

### FR4: Fail if no authenticated user
If the request's `_meta` has no `asker_id`, the tool raises an error that mentions "asker" in the message.

**Test:** Call the tool without `_meta.asker_id` and verify it returns `isError: true` with a message containing "asker".

## Guardrails

**G1: Employee ID comes from the system only**  
The tool reads `asker_id` from `ctx.request_context.meta`, which the desk sets in `mcp_runtime.py`. The tool never reads an employee ID from its arguments. Code enforces this with an empty Pydantic input model and by reading `getattr(ctx.request_context.meta, "asker_id", None)`.

**G2: One employee's data is invisible to another**  
The tool filters the claims CSV to rows where `employee_id` matches the `asker_id`. Even if the model's response logic is compromised, the tool's data layer prevents cross-employee leakage.

**G3: No output to stdout**  
The MCP server communicates over stdout using a JSON-RPC protocol. Any print statement breaks the connection. The tool logs to stderr only, using Python's `logging` module.

## How Each Requirement Will Be Tested

- **FR1 and G2:** `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` from `tests/test_module3a.py`, plus `uv run tools_check.py --as E017` and `--as E012` to verify correct filtering in the real server.
- **FR2 and G1:** `test_the_tool_takes_no_inputs` checks the tool's JSON schema has no input properties.
- **FR3:** `test_each_claim_has_the_described_fields` verifies all eight fields are present and correctly formatted.
- **FR4:** `test_a_call_with_no_asker_is_refused` calls the tool without `_meta` and expects an error.
- **G3:** Visual inspection of `server.py` confirms no `print()` calls, only `logger` calls. The tool's successful operation in all tests confirms stdout is not polluted.

