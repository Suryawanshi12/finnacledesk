# Requirements - Module 4: decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to enforce three financial rules (FIN-001, FIN-003, FIN-008) in plain Python. The function decides whether a confirmed expense claim should be approved automatically, refused, or sent to a manager for review. Because code can't be fooled by text that tries to give orders (like "pre-approved" printed on a receipt), the decision logic must be deterministic and testable.

## Functional Requirements

### FR1: Check meal limit by employee grade (FIN-001)
The function checks that the claim amount is at or under the meal limit for the employee's grade. The limits are in the rules dict: grade "1" is ₹1,500, grade "2" is ₹2,000, grade "3" is ₹2,500.

- If the grade is missing (empty string) or not in the meal_limit dict, the check fails and the claim goes to manager_review.
- If the amount is at or under the limit, the check passes.
- If the amount is over the limit by even ₹1, the check fails and the claim goes to manager_review.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR2: Check 30-day deadline (FIN-003)
The function checks that the expense_date is at most 30 days old (or whatever max_age_days is in the rules dict). The age is `(today - expense_date).days` as an integer.

- Parse expense_date from ISO string "YYYY-MM-DD" to datetime.date using `date.fromisoformat()`.
- Compare dates as date objects, never as text.
- If age ≤ max_age_days (30 days passes, 31 days fails), the check passes.
- If the check fails, the claim is refused with decided_by "FIN-003", unless FIN-008 also fails (see FR3).

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR3: Check for duplicates (FIN-008)
The function checks that no earlier claim from this employee has the same vendor and expense_date. Vendors match ignoring capitals and extra spaces: "Cafe  Aroma" and "CAFE AROMA" are the same vendor.

- Build a set of (normalized_vendor, date_string) pairs from earlier_claims at the start, once.
- Normalize a vendor by: lowercase, trim outer spaces, collapse runs of internal spaces to one space. This matches `claims_store.normalise_vendor()`.
- Normalize the current claim's vendor and check if (normalized_vendor, expense_date) is in the set.
- If it is in the set, the check fails and the claim is refused with decided_by "FIN-008".
- If earlier_claims is empty, the duplicate check automatically passes.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`.

### FR4: Check all three rules and record results
The function always checks all three rules (FIN-001, FIN-003, FIN-008) and records one check dict for each, regardless of whether earlier checks passed or failed. Each check dict has:
- `rule_id`: "FIN-001", "FIN-003", or "FIN-008"
- `name`: a short description like "Meal limit for grade", "Deadline", "Duplicate check"
- `checked`: a detailed description of what was compared, using the actual values. Example: "₹1,200 against the grade 3 limit of ₹2,500", "Expense date 2026-11-01 is 30 days old (limit: 30 days)", "Vendor 'cafe aroma' on 2026-11-01".
- `passed`: True or False

The checks list always has exactly three entries, in the order FIN-001, FIN-003, FIN-008.

**Test:** `test_each_check_says_what_was_compared`.

### FR5: Return the decision
Based on which checks passed or failed:
- If all three pass: `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`
- If FIN-008 fails (duplicate): `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}`
- If FIN-003 fails but FIN-008 passes: `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`
- If both FIN-003 and FIN-008 fail: `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}` (FIN-008 wins)
- If FIN-001 fails (over limit or unknown grade) but no refusal: `{"decision": "manager_review", "decided_by": "", "checks": [...]}`
- Anything not clearly approved or refused goes to manager_review with decided_by "".

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`.

## Guardrails

These are enforced by how the function is written:

**G1: Pure function, no external dependencies**
The function has no AI call, no file read, no database query, no system clock. Everything it needs arrives as arguments. This makes it deterministic (same inputs → same output) and easy to test without mocking.

**How enforced:** The function signature `decide_claim(claim, rules, earlier_claims, today)` receives everything. The function body uses only standard library datetime and built-in data structures. No imports of AI libraries, file I/O, or database clients.

**Test:** All tests in `test_module4.py` run without an API key, without files, without a database.

**G2: No claim is auto-approved unless all checks pass**
If we can't confirm that a claim is safe (unknown grade, over limit, past deadline, duplicate), it must not be approved. It goes to refused (for deadline or duplicate) or manager_review (for everything else).

**How enforced:** The decision logic checks that all three rules passed before returning "approved". If any check failed, the function returns "refused" (with the appropriate decided_by) or "manager_review".

**Test:** `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_no_known_limit_for_the_grade_goes_to_the_manager`, `test_thirty_one_days_old_is_refused_by_fin_003`, `test_a_duplicate_is_refused_by_fin_008`.

**G3: Duplicate detection cannot miss matches due to formatting**
An employee can't file the same expense twice by changing "Cafe Aroma" to "CAFE  AROMA". Vendor normalization treats these as identical.

**How enforced:** Build the duplicate set by normalizing every earlier_claims vendor (lowercase, trim, collapse spaces). Normalize the current claim's vendor the same way. The set lookup is case-insensitive and space-insensitive.

**Test:** `test_a_duplicate_is_refused_by_fin_008` with "Cafe  Aroma " (trailing space, double space) matching "CAFE AROMA".

**G4: Dates are compared as dates, not text**
Comparing "2026-12-09" and "2026-11-08" as strings would work, but only because ISO format sorts correctly. If a date were in a different format, string comparison would fail silently. We parse to date objects so any format error raises an exception immediately.

**How enforced:** Parse expense_date with `date.fromisoformat()`. Parse each earlier_claims date if needed. Subtract dates to get a timedelta, then `.days` for the integer age.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

## How Each Requirement Will Be Tested

1. **FR1 (meal limit):** Run `uv run pytest tests/test_module4.py::test_exactly_at_the_meal_limit_passes` and the three related tests. All must pass.

2. **FR2 (deadline):** Run `uv run pytest tests/test_module4.py::test_thirty_days_old_passes` and `test_thirty_one_days_old_is_refused_by_fin_003`. Both must pass.

3. **FR3 (duplicates):** Run `uv run pytest tests/test_module4.py::test_a_duplicate_is_refused_by_fin_008` and `test_same_vendor_on_another_day_is_not_a_duplicate`. Both must pass.

4. **FR4 (all checks recorded):** Run `uv run pytest tests/test_module4.py::test_each_check_says_what_was_compared`. Must pass with non-empty "checked" fields.

5. **FR5 (decision logic):** Run `uv run pytest tests/test_module4.py::test_a_claim_that_passes_all_three_rules_is_approved` and `test_a_duplicate_wins_over_the_deadline`. Both must pass.

6. **G1 (pure function):** Run all tests in test_module4.py. They need no API key, no files, no database. If they pass, the function is pure.

7. **G2 (no unsafe approval):** Run the tests for over-limit, unknown grade, old claims, duplicates. Each must go to manager_review or refused, never approved.

8. **G3 (vendor normalization):** `test_a_duplicate_is_refused_by_fin_008` uses "Cafe  Aroma " vs "CAFE AROMA". If it passes, normalization works.

9. **G4 (date comparison):** `test_thirty_days_old_passes` with expense_date "2026-11-09" and TODAY "2026-12-09" (exactly 30 days). If it passes, date arithmetic is correct.

10. **Full module success:** Run `uv run pytest tests/test_module4.py` (all tests), `uv run pytest` (all modules), the ask.py end-to-end test with RC-14, and `uv run check.py` (code quality). All must pass.
