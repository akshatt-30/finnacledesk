# Requirement Verification Questions - Module 3a

## Questions

### 1. How should the tool handle an unknown employee ID in the _meta?

The tests show that E999 (not in employees.csv) gets an empty list. Should the tool:

**A.** Return an empty list silently (matches the test expectation)  
**B.** Log a warning but return an empty list  
**C.** Raise an error because an unknown employee might mean a system misconfiguration  
**D.** Other (please describe)

**Recommended:** A — Return an empty list silently, matching test expectations. An unknown employee might be a test account or someone who hasn't submitted claims yet.

**Reason:** The test `test_an_unknown_employee_gets_no_claims` expects an empty list, not an error. This is simpler and more robust.

[Answer]: A

---

### 2. What fields should each claim include in the JSON response?

The test checks for these eight fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `submitted_on`. Should the tool:

**A.** Return exactly these eight fields, matching the CSV columns  
**B.** Include additional computed fields like "days_pending" or "is_overdue"  
**C.** Filter out sensitive fields like `decided_by`  
**D.** Other (please describe)

**Recommended:** A — Return exactly the eight fields the test expects, matching what's in the CSV (except we don't need `decided_by` since the test doesn't check for it).

**Reason:** The test explicitly checks for these fields. Adding more would be scope creep; this is part 3a only.

[Answer]: A

---

### 3. Should the tool's description explicitly state that amounts are integers in rupees?

Looking at the data, amounts are integers (650, 900, 1840, 400, 4200, 420). Should the description:

**A.** Say "amount in rupees as an integer"  
**B.** Say "amount in rupees" without specifying integer or decimal  
**C.** Say "amount" and let the model infer the unit from examples  
**D.** Other (please describe)

**Recommended:** A — Say "amount in rupees as an integer" for precision.

**Reason:** The AI model will use this description to interpret the data. Being explicit prevents confusion.

[Answer]:  A

---

### 4. How should the tool sort claims when multiple claims have the same submitted_on date?

E012 has two claims: EXP-0031 submitted 2026-12-02 and EXP-0027 submitted 2026-11-21. The test expects them in the order [EXP-0031, EXP-0027]. Should the tool:

**A.** Sort by submitted_on descending only (newest submission first)  
**B.** Sort by expense_date descending, then submitted_on descending  
**C.** Sort by submitted_on descending, then claim_id descending as a tiebreaker  
**D.** Other (please describe)

**Recommended:** A — Sort by submitted_on descending only. If two claims were submitted at the same time, their order doesn't matter to the user.

**Reason:** The requirement says "newest first" referring to submission, and the test validates this with submitted_on order.

[Answer]:  A

---

### 5. Should we validate that the CSV files exist and are readable when the server starts?

**A.** Yes, fail fast at startup if the data files are missing  
**B.** No, let the tool fail when first called if files are missing  
**C.** Check files exist but don't fail if they're empty  
**D.** Other (please describe)

**Recommended:** B — Let the tool fail when called. This matches how `search_handbook` works (it doesn't validate at startup).

**Reason:** Keeps the pattern consistent with the existing tool, and startup validation isn't in scope for this module.

[Answer]: B

---

### 6. Should the tool's input schema explicitly define an empty Pydantic model, or just omit parameters?

To ensure no inputs, the tool can:

**A.** Define an empty Pydantic model class (like `class GetMyExpenseClaimsInput(BaseModel): pass`)  
**B.** Use `ctx: Context` as the only parameter, following FastMCP patterns  
**C.** Define a model with no fields but keep it for consistency with search_handbook  
**D.** Other (please describe)

**Recommended:** C — Define an empty Pydantic model for consistency. This makes the "no inputs" design explicit and checkable.

**Reason:** `search_handbook` has `SearchHandbookInput` as a pattern, and an empty model makes the design decision visible in code.

[Answer]: B

---

## Assumptions

1. **CSV format is stable**: The tool assumes `data/expense_claims.csv` has the exact columns shown: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. If a column is missing or renamed, the tool will fail.

2. **Date format in CSV is YYYY-MM-DD**: The requirement specifies this format for the output, and the CSV data uses it consistently.

3. **Amounts are always integers**: The CSV shows integer amounts (no decimals), so the tool will treat them as integers.

4. **No concurrent writes to the CSV**: The tool reads the CSV file each time it's called. If another process writes to the file at the same time, behavior is undefined. For this classroom module, we assume single-user, single-process usage.

5. **UTF-8 encoding**: The CSV files use UTF-8 encoding, standard for modern Python.

6. **The decided_by field is not returned**: The test doesn't check for it, and it's not in the list of eight fields, so we won't include it in the output. This keeps the tool focused on what an employee needs to see about their own claims.

