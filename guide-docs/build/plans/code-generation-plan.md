# Code Generation Plan - Module 3a

## Steps

- [x] **Step 1:** Read `finnacle_mcp_server/server.py` to confirm the insertion point (after the `search_handbook` tool and before the end of the file).

- [x] **Step 2:** Define the empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields. This enforces that the tool accepts no arguments from the AI model.

- [x] **Step 3:** Write the tool function `get_my_expense_claims(ctx: Context)` with the `@mcp.tool()` decorator and a docstring that describes what it returns, including all eight fields and their formats (dates as YYYY-MM-DD, amounts as integers in rupees), and explicitly states it takes no input.

- [x] **Step 4:** Inside the function, read the asker with `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id` is `None`, raise a `ValueError` with a message that includes the word "asker".

- [x] **Step 5:** Add a log statement using `logger.info()` to record the tool call with the asker's ID, following the pattern in `search_handbook`.

- [x] **Step 6:** Read `data/expense_claims.csv` using Python's `csv.DictReader`, which parses each row as a dictionary with column names as keys.

- [x] **Step 7:** Filter the claims to include only rows where `employee_id` matches `asker_id`.

- [x] **Step 8:** Convert the `amount` field from string to integer for each claim.

- [x] **Step 9:** Sort the filtered claims by `submitted_on` in descending order (newest first).

- [x] **Step 10:** Build a list of dictionaries, each with eight fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount` (as int), `status`, and `submitted_on`. Exclude the `decided_by` field.

- [x] **Step 11:** Return the list as JSON using `json.dumps()` with `ensure_ascii=False`, matching the pattern in `search_handbook`.

- [x] **Step 12:** Add the new code to `finnacle_mcp_server/server.py` at the marked insertion point.

- [x] **Step 13:** Run `uv run pytest tests/test_module3a.py` and verify all tests pass.

- [x] **Step 14:** Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033.

- [x] **Step 15:** Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027 in that order.

- [x] **Step 16:** Run `uv run check.py` and verify every line passes.

