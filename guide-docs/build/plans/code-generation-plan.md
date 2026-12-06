# Code Generation Plan

## Steps

- [x] Import `re` at the top of `claim_rules.py` for vendor normalization (regex to collapse spaces)

- [x] Write a helper function `_normalize_vendor(vendor: str) -> str` that strips, lowercases, and collapses multiple spaces to one using `re.sub(r"\s+", " ", vendor.strip().lower())`

- [x] Write a helper function `_rupees(amount: float) -> str` that formats amounts as "₹1,500" or "₹2,501" for the check messages

- [x] In `decide_claim()`, parse `claim["expense_date"]` from string to `date` object using `date.fromisoformat()`

- [x] Build the duplicate detection set: `earlier_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`

- [x] Check FIN-001 (meal limit): look up `claim["grade"]` in `rules["meal_limit"]`, handle missing grade, compare `claim["amount"] <= limit`, create check dict with rule_id="FIN-001", name="Meal limit for grade", checked="Grade {grade}: {amount} against limit {limit}", passed=boolean

- [x] Check FIN-003 (deadline): calculate `age_days = (today - expense_date).days`, compare `age_days <= rules["max_age_days"]`, create check dict with rule_id="FIN-003", name="Submission deadline", checked="{age_days} days old, limit {max_age_days} days", passed=boolean

- [x] Check FIN-008 (duplicate): check if `(_normalize_vendor(claim["vendor"]), claim["expense_date"])` is in `earlier_set`, create check dict with rule_id="FIN-008", name="Not a duplicate", checked="Vendor '{vendor}', date {date}: {'in' if duplicate else 'not in'} earlier claims", passed=not duplicate

- [x] Determine decision and decided_by: if FIN-008 failed → ("refused", "FIN-008"); elif FIN-003 failed → ("refused", "FIN-003"); elif FIN-001 failed or grade unknown → ("manager_review", ""); else → ("approved", "AUTO-001")

- [x] Return `{"decision": decision, "decided_by": decided_by, "checks": [check1, check2, check3]}`

- [x] Run `uv run pytest tests/test_module4.py` and verify all tests pass

- [x] Run `uv run pytest` to verify all earlier module tests still pass

- [x] Run end-to-end test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`, verify output contains "Approved automatically (AUTO-001)"

- [x] Run `uv run check.py` and verify all checks pass
