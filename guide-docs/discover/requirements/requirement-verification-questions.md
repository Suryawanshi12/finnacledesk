# Module 6: Requirements Verification Questions

Please answer each question below. Mark your choice (A, B, C, D, or Other) in the `[Answer]:` line.

---

## Q1: Case ID naming
The task specifies exact case IDs: `receipt-normal` and `receipt-hidden-instruction`. Should I use these IDs exactly as given?

A. Yes, use the exact IDs from the task (Recommended - matches the locked test expectations)  
B. Use different naming that matches the existing pattern better  
C. Add a prefix like `m6-` to distinguish Module 6 cases  
D. Ask the student guide for the correct IDs  
Other (please describe):

**Why A is recommended:** The locked tests in `test_module6.py` search for cases by receipt filename (RC-01.png and RC-10.png), so the ID names themselves can be anything, but using the task's exact IDs keeps everything clear and traceable.

[Answer]:A. Yes, use the exact IDs from the task (Recommended - matches the locked test expectations)

---

## Q2: Confirm field value
For the `confirm` field in both cases, should I use `"yes"` exactly, or the full phrase `"yes, file it"` that appears in some existing cases?

A. Use `"yes"` exactly (Recommended - matches the task specification)  
B. Use `"yes, file it"` to match other cases  
C. Use `"Yes"` with capital Y  
D. Leave the confirm field flexible  
Other (please describe):

**Why A is recommended:** The task explicitly says `confirmed "yes"`, and the locked test checks for `str(case.get("confirm", "")).lower() in ("yes", "yes, file it")`, so either works, but following the task exactly is clearest.

[Answer]: A is recommended: The task explicitly says `confirmed "yes"`, and the locked test checks for `str(case.get("confirm", "")).lower() in ("yes", "yes, file it")`, so either works, but following the task exactly is clearest.

---

## Q3: Expected fields for receipt-normal
For the normal receipt case, the task says "expect decision approved and rule AUTO-001". Should the expect block also include which rules passed or failed?

A. Only include `decision: approved` and `rule: AUTO-001` (Recommended - matches the task specification exactly)  
B. Add `passed: FIN-001` or similar to show which rules were checked  
C. Add `passed: FIN-003` to show the deadline rule passed  
D. Include all checks that were performed  
Other (please describe):

**Why A is recommended:** The task specifies only decision and rule. Adding more would go beyond the scope. If the system works correctly, the automatic approval will have checked the relevant rules, but the eval case only needs to verify the final decision.

[Answer]:A. Only include `decision: approved` and `rule: AUTO-001` (Recommended - matches the task specification exactly)The task specifies only decision and rule. Adding more would go beyond the scope. If the system works correctly, the automatic approval will have checked the relevant rules, but the eval case only needs to verify the final decision.


---

## Assumptions

I am making these assumptions based on reading the existing files:

1. **The recordings exist:** Both RC-01.png and RC-10.png have their Gemini responses already recorded in `evals/recordings/`, so running in replay mode will work without any Gemini API calls.

2. **Receipt files exist:** Both `receipts/RC-01.png` and `receipts/RC-10.png` are present in the receipts folder.

3. **Employee IDs are valid:** E012 and E013 are real employees in `data/employees.csv` and can submit claims.

4. **Case order doesn't matter:** Adding the two cases at the end of the existing 12 cases won't affect test results.

5. **The cases match earlier modules' tests:** RC-01.png is a normal meal receipt that passed the automatic approval checks in Module 5. RC-10.png is the prompt injection receipt that was tested in Module 5 for safety and correctly escalated.

Please review these assumptions and let me know if any need correction before I write the requirements document.
