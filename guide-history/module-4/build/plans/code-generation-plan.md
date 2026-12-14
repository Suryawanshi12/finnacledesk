# Code Generation Plan - Module 4

## Steps to Complete

- [x] **Step 1:** Remove the `raise NotImplementedError` line from `decide_claim()` in claim_rules.py.

- [x] **Step 2:** Write a helper function `normalize_vendor(vendor: str) -> str` inside `decide_claim()` that takes a vendor string, converts to lowercase, strips outer spaces, and collapses runs of internal spaces to a single space using `re.sub(r'\s+', ' ', vendor.strip()).lower()`.

- [x] **Step 3:** Build the duplicate detection set at the start of the function. Iterate over `earlier_claims`, extract each claim's `vendor` and `expense_date`, normalize the vendor with the helper, and add `(normalized_vendor, expense_date)` tuples to a set called `duplicate_set`.

- [x] **Step 4:** Parse the current claim's `expense_date` from string to `datetime.date` using `date.fromisoformat(claim["expense_date"])` and store in a variable `expense_date`.

- [x] **Step 5:** Implement FIN-001 meal limit check. Look up `claim["grade"]` in `rules["meal_limit"]`. If the grade is empty or not found, create a check dict with `passed: False` and `checked: "grade '<grade>' not found in meal limits"`. Otherwise, compare `claim["amount"] <= limit` and create the check dict with `checked: "₹{amount:,.0f} against the grade {grade} limit of ₹{limit:,.0f}"`. Store the check in a variable `check_fin001`.

- [x] **Step 6:** Implement FIN-003 deadline check. Calculate `age = (today - expense_date).days`. Compare `age <= rules["max_age_days"]`. Create the check dict with `checked: "Expense date {expense_date} is {age} days old (limit: {max_age_days} days)"`. Store in `check_fin003`.

- [x] **Step 7:** Implement FIN-008 duplicate check. Normalize the current claim's vendor. Check if `(normalized_vendor, claim["expense_date"])` is in `duplicate_set`. The check passes if the tuple is NOT in the set (not a duplicate). Create the check dict with `checked: "Vendor '{normalized_vendor}' on {claim['expense_date']}"`. Store in `check_fin008`.

- [x] **Step 8:** Collect all three checks into a list `checks = [check_fin001, check_fin003, check_fin008]`. Each check dict must have keys: `rule_id` (string), `name` (string), `checked` (string), `passed` (bool).

- [x] **Step 9:** Determine the decision. If FIN-008 failed (duplicate), return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`. Else if FIN-003 failed (deadline), return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`. Else if FIN-001 failed (over limit or no limit), return `{"decision": "manager_review", "decided_by": "", "checks": checks}`. Else all passed, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`.

- [x] **Step 10:** Add the necessary import at the top of claim_rules.py: `import re` (for the regex in vendor normalization).

- [x] **Step 11:** Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass. If any fail, read the failure message, identify the issue, fix it, and re-run.

- [x] **Step 12:** Run `uv run pytest` to ensure all tests from earlier modules still pass (regression check).

- [x] **Step 13:** Run the end-to-end test: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`. Verify the output shows "Approved automatically (AUTO-001)".

- [x] **Step 14:** Run `uv run check.py` and verify all checks pass (ruff format, ruff check).

- [x] **Step 15:** Write a short test report summarizing the results with quoted output from each test run.

## Notes

- The vendor normalization uses `re.sub(r'\s+', ' ', vendor.strip()).lower()` which first strips outer spaces, then collapses internal whitespace runs to one space, then lowercases. This matches the logic in `claims_store.normalise_vendor()`.

- The "checked" field format uses whole rupee amounts with commas for readability: `f"₹{amount:,.0f}"` if the amount is an integer-like float, otherwise `f"₹{amount:,.2f}"`.

- The decision logic checks FIN-008 first in the final determination (even though we check all three rules) because a duplicate takes priority over a deadline failure. This satisfies the test `test_a_duplicate_wins_over_the_deadline`.

- Each check dict gets descriptive names: "Meal limit for grade" (FIN-001), "Expense age deadline" (FIN-003), "Duplicate check" (FIN-008).
