# Requirements - Module 1: The Gemini Call

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can send employee questions to Gemini and show the answer with accurate token counts for cost tracking.

## Functional Requirements

### FR1: Call Gemini with the right parameters
Create a Gemini client with the API key from the environment (`GEMINI_API_KEY`), then call `client.models.generate_content()` with:
- `model=MODEL_NAME` (the given constant "gemini-3.5-flash-lite")
- `contents=message_text` (the employee's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (tells Gemini it's FinnacleDesk)

**Test:** The test `test_it_sends_the_question_and_the_instruction` checks that the model name, message text, and system instruction reach Gemini correctly.

### FR2: Return the answer and real token counts
Read the answer from `response.text` (empty string if none) and the token counts from `response.usage_metadata` (fields `prompt_token_count`, `candidates_token_count`, `total_token_count`). Map these to the return dictionary with keys `input_tokens`, `output_tokens`, `total_tokens`. Never estimate or invent token counts: LangSmith calculates cost from these numbers.

**Test:** `test_it_returns_the_answer` checks the reply text, and `test_it_returns_the_real_token_counts` verifies the token counts come from the response's usage_metadata with the correct key names.

### FR3: Retry on failure, up to 3 attempts
If the Gemini call raises any exception, wait and try again. Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. The first retry waits 1 second, the second waits longer (up to 4 seconds). After 3 failed attempts, raise `GeminiAPIError` with a short message like "Failed after 3 attempts".

**Test:** `test_a_failure_is_retried` checks that one failure leads to a second attempt that succeeds. `test_it_gives_up_after_three_attempts` checks that after 3 failures, the function raises `GeminiAPIError` and doesn't try a fourth time.

### FR4: Report call duration including retries
Measure the time from the start of the function to the end, including all retry waits. Return this as `duration` (a number in seconds). This shows the employee how long they actually waited for an answer.

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a non-negative number.

## Guardrails

### GR1: API key stays in .env
The key is read from the environment using `os.getenv("GEMINI_API_KEY")`. Code must never log the key, print it, or write it into any file. This prevents accidental key exposure.

**Enforcement:** Code review before commit. The finish stage runs a grep check on staged files to catch any hardcoded keys.

### GR2: Keep the given decorator and libraries
The `@traceable` line above `call_gemini()` and the library versions in `pyproject.toml` are locked. Don't change them. This ensures LangSmith tracing works and the tests run with the expected library behavior.

**Enforcement:** The locked test file and checklist verify the decorator is present. Manual check of `pyproject.toml` before commit.

### GR3: Don't change locked files
`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` are given and already work. Only `gemini_client.py` changes (specifically the body of `call_gemini()`). This keeps the module focused on one task.

**Enforcement:** The execution plan checklist and git diff review before commit.

## How Requirements Are Tested

1. **Unit tests:** `uv run pytest tests/test_module1.py` runs 7 tests with a fake Gemini, checking the call parameters, return structure, retry behavior, and token counts.

2. **Live CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` sends a real question to Gemini, prints the reply, and shows the actual token usage.

3. **Full system check:** `uv run check.py` validates the environment, chat endpoint, and that Gemini answers a test question.

4. **Key safety check:** `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` searches staged files for API key patterns. The check passes if it finds nothing (grep returns no matches).
