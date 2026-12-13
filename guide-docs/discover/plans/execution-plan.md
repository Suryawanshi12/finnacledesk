# Module 3b: Execution plan

## Files to change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`. Use a regex pattern to find staff IDs (E or e followed by three digits), compare them case-insensitively to the asker's ID, and return a refusal dict with title and reason if any other employee ID is found, or None otherwise.

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`. Build a LangGraph `StateGraph` with:
- A `TypedDict` state holding the conversation (list of `Content`), steps, reply, ai_calls, and token counts
- A model step that calls `call_model()`, appends the result to the conversation and steps, and updates token counts
- A tool step that calls each requested tool with `call_tool()`, collects results, appends a tool reply `Content`, and adds tool steps
- A routing edge that checks if the model asked for tools and if fewer than `MAX_AI_CALLS` have been made; if both are true, go back to the model step, otherwise end
- The graph starts at the model step with the user's message in the conversation

## Tests to run

After writing the code:

1. **Unit tests**: `uv run pytest tests/test_module3b.py` must pass all tests:
   - Guard refuses another employee's ID
   - Guard allows own ID or no ID
   - Refused message makes no AI or tool call
   - Agent calls tool then answers
   - Steps are in order
   - Tokens are added up
   - Agent stops after 4 AI calls
   - Two messages in a row via the chat route

2. **CLI tests** (integration through `ask.py`):
   - `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
   - `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only
   - `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI or tool call

3. **System check**: `uv run check.py` passes every line

## What will not be done

The following are not part of this module:

- **No conversation memory**: each message is handled independently; history is not passed to the agent
- **No questions back to the user**: the agent does not ask clarifying questions; it uses tools or says it couldn't answer
- **No YAML allow-list**: all MCP tools are available to the agent
- **No changes to given files**: `mcp_runtime.py`, `model_tools.py`, `handler.py`, `tests/test_module3b.py` stay unchanged
- **No new test file**: the locked tests are enough; a new test file is optional

## Order of work

1. Write `guard.refusal_for()` first (simpler, no dependencies)
2. Write `agent.answer()` with the LangGraph structure
3. Run the unit tests to catch errors
4. Run the CLI tests to verify end-to-end behavior
5. Run `check.py` to confirm the full system still works

This is one deliverable: the guard and the agent, tested together.
