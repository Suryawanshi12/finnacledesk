"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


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
    # Helper function to normalize vendor names for duplicate detection
    def normalize_vendor(vendor: str) -> str:
        """Lowercase, trim outer spaces, collapse internal runs of spaces to one."""
        return re.sub(r'\s+', ' ', vendor.strip()).lower()
    
    # Build duplicate detection set from earlier claims
    duplicate_set = set()
    for earlier in earlier_claims:
        normalized = normalize_vendor(earlier["vendor"])
        duplicate_set.add((normalized, earlier["expense_date"]))
    
    # Parse the expense date from string to date object
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # FIN-001: Check meal limit for the employee's grade
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    
    if not grade or grade not in meal_limits:
        check_fin001 = {
            "rule_id": "FIN-001",
            "name": "Meal limit for grade",
            "checked": f"grade '{grade}' not found in meal limits",
            "passed": False
        }
    else:
        limit = meal_limits[grade]
        amount = claim["amount"]
        passed = amount <= limit
        check_fin001 = {
            "rule_id": "FIN-001",
            "name": "Meal limit for grade",
            "checked": f"₹{amount:,.0f} against the grade {grade} limit of ₹{limit:,.0f}",
            "passed": passed
        }
    
    # FIN-003: Check deadline (expense must be at most max_age_days old)
    age = (today - expense_date).days
    max_age = rules["max_age_days"]
    passed_deadline = age <= max_age
    check_fin003 = {
        "rule_id": "FIN-003",
        "name": "Expense age deadline",
        "checked": f"Expense date {expense_date} is {age} days old (limit: {max_age} days)",
        "passed": passed_deadline
    }
    
    # FIN-008: Check for duplicate (same vendor and date)
    normalized_vendor = normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in duplicate_set
    check_fin008 = {
        "rule_id": "FIN-008",
        "name": "Duplicate check",
        "checked": f"Vendor '{normalized_vendor}' on {claim['expense_date']}",
        "passed": not is_duplicate
    }
    
    # Collect all checks
    checks = [check_fin001, check_fin003, check_fin008]
    
    # Determine the decision based on which checks passed
    # Priority: FIN-008 (duplicate) > FIN-003 (deadline) > FIN-001 (meal limit)
    if not check_fin008["passed"]:
        # Duplicate takes priority over all other failures
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    elif not check_fin003["passed"]:
        # Deadline failure (and not a duplicate)
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    elif not check_fin001["passed"]:
        # Meal limit failure or unknown grade (not approved, not refused)
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
    else:
        # All three rules pass
        return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}

