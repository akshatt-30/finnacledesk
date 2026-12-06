"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: strip, lowercase, collapse multiple spaces to one."""
    return re.sub(r"\s+", " ", vendor.strip().lower())


def _rupees(amount: float) -> str:
    """Format amount as ₹1,500 or ₹2,501."""
    return f"₹{amount:,.0f}" if float(amount).is_integer() else f"₹{amount:,.2f}"


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Parse expense date from string to date object
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Build duplicate detection set: (normalized_vendor, date) pairs from earlier claims
    earlier_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
    
    # Check FIN-001: meal limit by grade
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    amount = float(claim["amount"])
    
    if grade and grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        fin001_checked = f"Grade {grade}: {_rupees(amount)} against limit {_rupees(limit)}"
    else:
        # No known limit for this grade
        limit = None
        fin001_passed = False
        fin001_checked = f"Grade {grade or '(empty)'}: no limit found in rules"
    
    check_fin001 = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Check FIN-003: submission deadline
    age_days = (today - expense_date).days
    max_age_days = rules["max_age_days"]
    fin003_passed = age_days <= max_age_days
    
    check_fin003 = {
        "rule_id": "FIN-003",
        "name": "Submission deadline",
        "checked": f"{age_days} days old, limit {max_age_days} days",
        "passed": fin003_passed
    }
    
    # Check FIN-008: duplicate
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    
    check_fin008 = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": f"Vendor '{claim['vendor']}', date {claim['expense_date']}: {'in' if is_duplicate else 'not in'} earlier claims",
        "passed": not is_duplicate
    }
    
    # Determine decision and decided_by
    # Priority: duplicate > deadline > meal limit/unknown grade
    if is_duplicate:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed or limit is None:
        # Over limit or no known limit for grade
        decision = "manager_review"
        decided_by = ""
    else:
        # All three rules pass
        decision = "approved"
        decided_by = "AUTO-001"
    
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": [check_fin001, check_fin003, check_fin008]
    }
