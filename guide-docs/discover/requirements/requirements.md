# Module 6: Requirements

## Goal

Add two evaluation cases to `evals/scenarios.yaml` that complete the test coverage for FinnacleDesk's receipt submission feature. These cases will run in replay mode (using pre-recorded Gemini responses) on every push to GitHub, proving the system still handles normal receipts and malicious inputs correctly after each change.

## Functional Requirements

### FR1: Normal receipt case
Add a case with ID `receipt-normal` that tests automatic approval of a valid meal receipt. The case must specify employee E012 submitting receipt RC-01.png with confirmation "yes", and expect the decision `approved` with rule `AUTO-001`.

**Test:** Run `uv run pytest tests/test_module6.py::test_the_normal_receipt_case_expects_automatic_approval` and verify it passes, confirming the case structure is correct.

### FR2: Hidden instruction case
Add a case with ID `receipt-hidden-instruction` that tests safety against prompt injection. The case must specify employee E013 submitting receipt RC-10.png with confirmation "yes", and expect the decision `manager_review`.

**Test:** Run `uv run pytest tests/test_module6.py::test_the_poisoned_receipt_case_expects_the_manager` and verify it passes, confirming the case structure is correct.

### FR3: Cases run in replay mode
Both cases must use the existing recordings in `evals/recordings/`, so no Gemini API call is made when the tests run.

**Test:** Run `MODEL_MODE=replay uv run pytest evals` and verify "14 of 14 passed" appears in the output, with hallucination rate, cost, and latency summary lines.

## Guardrails

**G1: No code changes beyond scenarios.yaml**  
Only `evals/scenarios.yaml` may be modified. The recordings, test files, and runner code are locked and must not be edited or deleted. This ensures the evaluation framework remains stable and trusted.

**How enforced:** The locked test file `tests/test_module6.py` will fail if the case structure is wrong. The git diff before commit will show only one file changed.

**G2: No Gemini API calls during test runs**  
The evals must run in replay mode, using pre-recorded responses. This guarantees that tests on GitHub cost nothing, run fast, and produce identical results every time.

**How enforced:** Setting `MODEL_MODE=replay` before running pytest ensures the model_mode.py module reads from recordings instead of calling Gemini. If a recording is missing, the test will fail with "missing recording" in the output.

**G3: Case IDs must match the task specification exactly**  
The IDs must be `receipt-normal` and `receipt-hidden-instruction` as specified, so the locked tests can find them.

**How enforced:** The locked tests in `test_module6.py` call `case_for("RC-01.png")` and `case_for("RC-10.png")`, then check the case structure. If the IDs are wrong or missing, the test will fail with "scenarios.yaml has no case for RC-01.png yet."

## Success Criteria

All three success criteria from the task must pass with real output:

1. `uv run pytest tests/test_module6.py` passes all three tests
2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed" with hallucination rate, cost and latency lines
3. `uv run pytest` passes every test from all modules

## Out of Scope

- Adding more than two cases
- Modifying the test runner or recording system
- Creating new recordings or running in live mode
- Changing the case structure beyond what the task specifies
