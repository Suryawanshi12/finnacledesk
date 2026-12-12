# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill the body of `call_gemini(message_text, system_instruction)` function.

**Why:** This is the only piece missing. The function signature, imports, constants, error class, and `@traceable` decorator are already in place.

**Changes in order:**
1. Add the `@retry` decorator from tenacity above the function (below the `@traceable` line)
2. Add timing: record start time
3. Create the Gemini client with the API key from environment
4. Call `client.models.generate_content()` with model, contents, and config
5. Extract the reply text from response (empty string if none)
6. Extract token counts from `response.usage_metadata`
7. Calculate duration
8. Return dictionary with reply, usage_metadata, and duration
9. Wrap the retry logic to raise `GeminiAPIError` after 3 failures

## Tests to Write

No new test files needed. The existing `tests/test_module1.py` has 7 tests that cover:
- Returning the answer text
- Returning real token counts with correct key names
- Sending the right parameters to Gemini
- Reporting call duration
- Retrying on failure
- Giving up after 3 attempts
- Live Gemini test (marked as `@pytest.mark.live`, skipped unless `RUN_LIVE=1`)

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module1.py` (all tests except live)
2. **Live CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012`
3. **Full validation:** `uv run check.py`

## What We Will NOT Do

- **No changes to other files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and the test file stay as they are
- **No new error handling in handler.py:** It already catches `GeminiAPIError` and shows a friendly message
- **No logging of API keys or response contents:** Only log high-level events like "Calling Gemini" or "Retry attempt N"
- **No configuration changes:** `pyproject.toml` and the `@traceable` decorator stay unchanged
- **No conversation history handling:** Module 1 sends only the current message; history comes in Module 3

## Success Criteria

The execution plan is complete when:
1. `gemini_client.py` has a working `call_gemini()` function body
2. All 7 tests in `test_module1.py` pass (except the live test, which is skipped)
3. The CLI command returns a real Gemini answer with token counts
4. `check.py` passes all validation checks
