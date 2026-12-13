# Requirements Verification Questions - Module 4

Before writing the requirements document, I need to clarify a few details to ensure the implementation is correct.

## Question 1: Vendor normalization in duplicate detection
When comparing vendors for FIN-008 duplicate detection, the docstring says "ignoring capitals and extra spaces". The example shows "Cafe  Aroma" matching "CAFE AROMA".

**Options:**
A) Normalize by: lowercase + trim outer spaces + collapse internal runs of spaces to one (Recommended)
B) Normalize by: lowercase only, keeping all spaces as-is
C) Normalize by: remove all spaces entirely
D) Other (please describe)

**Why I recommend A:** This matches the example in the docstring, and `claims_store.py` has a `normalise_vendor()` function that does exactly this. We should use the same logic so our duplicate check aligns with what the database might do.

[Answer]:A:** This matches the example in the docstring, and `claims_store.py` has a `normalise_vendor()` function that does exactly this. We should use the same logic so our duplicate check aligns with what the database might do.


## Question 2: Date parsing from the expense_date string
The claim dict has `expense_date` as a string in "YYYY-MM-DD" format. When comparing dates for FIN-003, should I:

**Options:**
A) Parse to `datetime.date` using `datetime.date.fromisoformat()` (Recommended)
B) Parse using `datetime.datetime.strptime()`
C) Compare as strings directly (the format sorts correctly)
D) Other (please describe)

**Why I recommend A:** The rules say "Compare dates as dates (datetime.date), never as text." The `fromisoformat()` method is the standard way to parse ISO date strings in Python 3.7+.

[Answer]:A:** The rules say "Compare dates as dates (datetime.date), never as text." The `fromisoformat()` method is the standard way to parse ISO date strings in Python 3.7+.

## Question 3: Tie-breaking when both FIN-003 and FIN-008 fail
The test `test_a_duplicate_wins_over_the_deadline` says that when a claim is both old (past deadline) AND a duplicate, FIN-008 should be the `decided_by` value. This implies checking order matters.

**Options:**
A) Check FIN-001, then FIN-003, then FIN-008; first failure stops and sets decided_by (Recommended)
B) Check all three rules, then pick FIN-008 if it failed along with others
C) Check FIN-008 first to give it priority
D) Other (please describe)

**Why I recommend A:** The docstring lists the rules "in this order" (FIN-001, FIN-003, FIN-008), and the test expects FIN-008 to win. If we check in order but always check duplicates last, then when both FIN-003 and FIN-008 fail, the last check (FIN-008) becomes the decided_by. This is simpler than special logic.

[Answer]:D — Check and record all three rules (FIN-001, FIN-003, FIN-008) independently. If both FIN-003 and FIN-008 fail, the claim must be refused under FIN-008 because duplicate detection takes priority over the deadline failure. Do not stop checking after the first failure.
## Question 4: What "checked" should contain for each rule
Each check dict needs `"checked": "<what was compared>"`. For clarity:

**Options:**
A) FIN-001: "₹X against limit of ₹Y for grade Z"; FIN-003: "expense date YYYY-MM-DD is N days old (limit: 30)"; FIN-008: "vendor 'X' on YYYY-MM-DD" (Recommended)
B) FIN-001: just the amount; FIN-003: just the date; FIN-008: just vendor and date
C) FIN-001: "amount ≤ limit"; FIN-003: "age ≤ 30 days"; FIN-008: "not a duplicate"
D) Other (please describe)

**Why I recommend A:** The test checks that `check["checked"]` exists and is not empty. Option A gives useful information for auditing what values were actually compared, which helps the student understand what the desk checked.

[Answer]:A — Each check must contain a meaningful description of the values compared, using plain language and whole rupee amounts with commas. For example, FIN-001: "₹1,200 against the grade 3 limit of ₹2,500"; FIN-003: "Expense date 2026-11-01 is 30 days old (limit: 30 days)"; FIN-008: "Vendor 'CAFE AROMA' on 2026-11-01". Every check must have a non-empty checked field.

## Question 5: Edge case - expense_date equals today
If a claim's expense_date is today (TODAY - 0 days), should it pass FIN-003?

**Options:**
A) Yes, 0 days old is within 30 days (Recommended)
B) No, treat same-day claims as suspicious
C) Send to manager_review as an edge case
D) Other (please describe)

**Why I recommend A:** The rule is "at most max_age_days old". Zero days is definitely at most 30 days. The test checks that 30 days passes and 31 fails, implying ≤ 30 is the boundary.

[Answer]:A:** The rule is "at most max_age_days old". Zero days is definitely at most 30 days. The test checks that 30 days passes and 31 fails, implying ≤ 30 is the boundary.

## Question 6: Missing or invalid grade handling
If the grade is an empty string or not in the meal_limit dict, the function should return manager_review. Should the check show:

**Options:**
A) `"checked": "grade 'X' not found in meal limits"` and `passed: False` (Recommended)
B) Skip writing the FIN-001 check entirely
C) Write the check with `passed: False` and `checked: "unknown grade"`
D) Other (please describe)

**Why I recommend A:** This clearly documents why the claim went to manager review, which is important for the audit trail.

[Answer]:A) `"checked": "grade 'X' not found in meal limits"` and `passed: False` (Recommended)

---

## Assumptions

Based on the code I've read, I'm making these assumptions unless you tell me otherwise:

1. **The function is deterministic:** Given the same inputs, it always returns the same result. No randomness, no external state.

2. **The rules are independent in their checks:** We check all three rules and collect all three check results, even if one fails. The decision (approved/refused/manager_review) depends on which rules failed, but the checks list always has three entries.

3. **Date arithmetic:** When calculating age, we use `(today - expense_date).days` to get the integer number of days.

4. **Return structure:** The function always returns a dict with exactly three keys: `decision`, `decided_by`, and `checks` (a list of three check dicts).

5. **Vendor normalization in the duplicate set:** We build the set once at the start, normalizing each vendor from earlier_claims, then normalize the current claim's vendor once and check if the (normalized_vendor, date) pair is in the set.

6. **Empty earlier_claims:** If earlier_claims is an empty list, the duplicate check automatically passes (no duplicates exist).

Please confirm these assumptions or correct any that are wrong.
