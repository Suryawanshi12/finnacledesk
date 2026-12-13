# Execution Plan - Module 4

## Files to Change

**claim_rules.py** — Fill in the `decide_claim()` function body (currently raises NotImplementedError).

This is the only application code file that changes in this module.

## Files to Add

None. The module has one deliverable: the implementation of `decide_claim()`.

## What Will Not Change

- **tests/test_module4.py** — Locked. These tests define the contract. If I want additional tests, I'll add them in a new file like `tests/test_module4_extra.py`.
- **claim_decision.py** — Given. This orchestrates the decision: it loads rules, looks up the employee's grade, fetches earlier claims, calls `decide_claim()`, then applies the desk's guardrails (meal category, receipt text checks, AUTO-001 limit).
- **receipt_reader.py, receipt_flow.py, claims_store.py, handler.py** — Given. These handle the receipt reading, the confirm/correct/cancel flow, and the database.
- **data/rule_card.csv, data/employees.csv** — Given. The function reads these through `claim_decision.py`, not directly.

## Implementation Order

1. **Write the vendor normalization helper** inside `decide_claim()` or as a local function. This matches the logic in `claims_store.normalise_vendor()`: lowercase, strip outer spaces, collapse internal runs of spaces to one.

2. **Build the duplicate detection set** at the start of `decide_claim()`. Iterate over `earlier_claims`, normalize each vendor, pair it with the expense_date string, and add to a set. This is built once, so each duplicate check is a single O(1) lookup.

3. **Parse the expense_date** from the claim dict using `date.fromisoformat()`. This converts "YYYY-MM-DD" to a `datetime.date` object so we can do date arithmetic.

4. **Check FIN-001 (meal limit)** — Look up the grade in `rules["meal_limit"]`. If the grade is missing or not in the dict, the check fails. Otherwise, compare `claim["amount"]` ≤ limit. Record the check with rule_id "FIN-001", name "Meal limit for grade", checked "<amount> against the grade <grade> limit of <limit>", and passed True/False.

5. **Check FIN-003 (deadline)** — Calculate age as `(today - expense_date).days`. Compare age ≤ `rules["max_age_days"]`. Record the check with rule_id "FIN-003", name "Expense age deadline", checked "Expense date <date> is <age> days old (limit: <max> days)", and passed True/False.

6. **Check FIN-008 (duplicates)** — Normalize the claim's vendor and check if `(normalized_vendor, expense_date)` is in the duplicate set. Record the check with rule_id "FIN-008", name "Duplicate check", checked "Vendor '<normalized_vendor>' on <expense_date>", and passed True/False (passed is True if NOT in the set).

7. **Determine the decision** — Based on which checks passed:
   - All three pass → `{"decision": "approved", "decided_by": "AUTO-001"}`
   - FIN-008 fails → `{"decision": "refused", "decided_by": "FIN-008"}` (duplicate wins over deadline)
   - FIN-003 fails but FIN-008 passes → `{"decision": "refused", "decided_by": "FIN-003"}`
   - FIN-001 fails but no refusal → `{"decision": "manager_review", "decided_by": ""}`

8. **Return the result dict** with keys `decision`, `decided_by`, and `checks` (a list of the three check dicts in order: FIN-001, FIN-003, FIN-008).

## Tests to Run

After implementation:

1. **Unit tests:** `uv run pytest tests/test_module4.py` — All 11 tests must pass.
2. **Regression tests:** `uv run pytest` — All tests from earlier modules must still pass.
3. **End-to-end test:** `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` — Must show "Approved automatically (AUTO-001)".
4. **Code quality:** `uv run check.py` — All checks must pass.

## What Will Not Be Done

This module has one deliverable: `decide_claim()`. Here are things I will not build, but could suggest at the end:

- A command-line tool to test a single claim without the full desk (would call `decide_claim()` directly).
- Additional test cases beyond the 11 in test_module4.py (like testing vendors with punctuation, or claims exactly on the boundary of midnight).
- Logging inside `decide_claim()` (the function is pure, so logging would be a side effect).
- Validation of the claim dict's shape (we assume the caller passes a valid dict with the required keys).
- Caching or memoization (not needed for a single-call function in a single-threaded app).
