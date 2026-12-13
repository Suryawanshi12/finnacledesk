# Module 3b: Code generation plan

## Step 1: Implement the guard in `guard.py`
- [x] Import `re` for regex matching
- [x] Write a regex pattern to find staff IDs: `r'[Ee]\d{3}'` (E or e followed by three digits)
- [x] In `refusal_for(text, asker_id)`:
  - [x] Use `re.findall()` to extract all staff ID matches from the text
  - [x] Convert each match to uppercase for comparison
  - [x] Check if any match (uppercased) is not equal to `asker_id.upper()`
  - [x] If yes, return `{"title": "Access denied", "reason": "You can only view your own expense claims and information."}`
  - [x] If no other employee IDs found, return `None`

## Step 2: Implement the agent state structure in `agent.py`
- [x] Import `TypedDict` from `typing`
- [x] Import `Content` from `google.genai.types`
- [x] Import `ClientSession` from `mcp`
- [x] Import `StateGraph, START, END` from `langgraph.graph`
- [x] Import the helpers: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step` from `model_tools`
- [x] Import `time` for timing tool calls
- [x] Define `AgentState` as a TypedDict with keys:
  - [x] `conversation: list[Content]` - the full conversation for Gemini
  - [x] `steps: list[dict]` - the "What I did" steps
  - [x] `reply: str` - the final reply text
  - [x] `ai_calls: int` - count of AI calls made
  - [x] `input_tokens: int` - total input tokens
  - [x] `output_tokens: int` - total output tokens
  - [x] `total_tokens: int` - total tokens
  - [x] `tool_results: list[dict]` - collected tool results for handler

## Step 3: Implement the model step
- [x] Define `async def model_step(state: AgentState) -> AgentState:`
- [x] Get `tools` by calling `await list_tools(state["session"])`
- [x] Call `result = await call_model(state["conversation"], tools)`
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Append `ai_step(state["ai_calls"] + 1, result)` to `state["steps"]`
- [x] Update `state["ai_calls"]` by adding 1
- [x] Update token counts: add `result["usage_metadata"]` to the state's token fields
- [x] If `result["text"]` is not empty, set `state["reply"] = result["text"]`
- [x] Store `result["tool_calls"]` in state for the routing edge to check
- [x] Return the updated state

## Step 4: Implement the tool step
- [x] Define `async def tool_step(state: AgentState) -> AgentState:`
- [x] Get the tool calls from state (stored by model step)
- [x] Create an empty list `calls_and_results = []`
- [x] For each tool call:
  - [x] Record the start time with `time.time()`
  - [x] Try to call the tool: `result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`
  - [x] If it fails, catch the exception and store it as the result
  - [x] Calculate `seconds = round(time.time() - start, 2)`
  - [x] Append `tool_step(call.name, result, seconds)` to `state["steps"]`
  - [x] Append `{"name": call.name, "data": result}` to `state["tool_results"]`
  - [x] Append `(call, result)` to `calls_and_results`
- [x] Append `tool_reply(calls_and_results)` to `state["conversation"]`
- [x] Return the updated state

## Step 5: Implement the routing edge
- [x] Define `def should_continue(state: AgentState) -> str:`
- [x] Get `tool_calls` from state
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
- [x] If `tool_calls` is empty or None, return `END`
- [x] Otherwise return `"tools"` (the name of the tool step node)

## Step 6: Build the StateGraph
- [x] In `answer(session, text, asker_id)`:
- [x] Create the initial state dict with:
  - [x] `conversation` = `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - [x] `steps` = `[]`
  - [x] `reply` = `""`
  - [x] `ai_calls` = `0`
  - [x] All token counts = `0`
  - [x] `tool_results` = `[]`
  - [x] `session` = `session` (pass through for the steps to use)
  - [x] `asker_id` = `asker_id` (pass through for tool calls)
- [x] Create `graph = StateGraph(AgentState)`
- [x] Add the model step: `graph.add_node("model", model_step)`
- [x] Add the tool step: `graph.add_node("tools", tool_step)`
- [x] Add edge from START to "model"
- [x] Add conditional edge from "model" using `should_continue`
- [x] Add edge from "tools" back to "model"
- [x] Compile the graph: `app = graph.compile()`
- [x] Run the graph: `final_state = await app.ainvoke(initial_state)`
- [x] Return a dict with the required keys from `final_state`

## Step 7: Run unit tests
- [x] Run `uv run pytest tests/test_module3b.py -v` to see detailed results
- [x] Fix any failures by checking the state updates and edge logic
- [x] Ensure all 8 tests pass

## Step 8: Run CLI integration tests
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify EXP-0033 is mentioned
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI or tool call

## Step 9: Run system check
- [x] Run `uv run check.py` and verify all checks pass

## Step 10: Write test report
- [x] Document the real output from each test run
- [x] Confirm all success criteria are met with quoted output
