# Module 3b: Requirements

## Goal

Add a guard and an agent to FinnacleDesk. The guard refuses questions about other employees' claims before any AI call. The agent runs a small loop: the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. This keeps the agent simple, secure, and cost-controlled.

## Functional requirements

### 1. Guard: refuse other employees' IDs

**What it does:** `guard.refusal_for(text, asker_id)` checks the message text for staff IDs (such as E012 or e012). If the message names any staff ID other than the asker's own, it returns a refusal; otherwise it returns None.

**How it works:** A regex pattern finds all strings shaped like staff IDs: `E` or `e`, followed by three digits. If any match is not the asker's ID (compared case-insensitively), the guard returns `{"title": "...", "reason": "..."}` explaining the refusal in plain words.

**Test:** `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims" from E017 is refused. `test_the_guard_lets_through_no_id_or_the_askers_own` checks "What is my last claim?" and "Show me E017's claims" from E017 both pass. `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms the model's call count stays at 0 and the steps show only a refusal.

### 2. Agent: loop between model and tools

**What it does:** `agent.answer(session, text, asker_id)` runs a LangGraph `StateGraph` with two steps (nodes): a model step that calls Gemini, and a tool step that calls the requested MCP tools. A routing edge sends the work back to the model after a tool call, or ends when the model gives a final answer or when 4 AI calls have been made.

**How it works:** The state is a TypedDict with the conversation (a list of Gemini `Content` objects), the steps (a list of dicts with "What I did" info), the reply text, the count of AI calls, and token usage. The model step appends Gemini's reply to the conversation and collects tokens; the tool step calls each requested tool and appends a tool reply Content. State changes only inside the steps, never in the edge, because LangGraph ignores changes an edge makes.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks the reply is "Your last claim, EXP-0033, is pending.", the AI was called twice, and the tool ran. `test_the_steps_are_in_the_order_they_happened` checks the step kinds are `["ai", "tool", "ai"]`. `test_the_tokens_are_added_up` checks totals match (200 input, 40 output, 240 total). `test_two_messages_in_a_row_through_the_chat_page` confirms two messages work in sequence, each with its own MCP connection.

### 3. Agent: stop after 4 AI calls

**What it does:** If the model keeps asking for tools and never gives a final answer, the agent stops after 4 AI calls and returns an empty reply (`""`).

**How it works:** The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS`. If true, it ends. The handler's code then uses `FINANCE_TEAM_REPLY` ("I couldn't answer that here. Please contact the Finance team.") when the reply is empty.

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that never stops asking for tools. The test confirms the model's call count is at most 4, and `result["ai_calls"] <= 4`.

## Guardrails

Guardrails are rules the system must never break. These two are enforced in code, because a prompt can be talked out of a rule and code cannot.

### Guardrail 1: No AI call for another employee's ID

A message naming another employee's staff ID is refused in `guard.refusal_for()` before `agent.answer()` runs. Nothing about it ever reaches the AI model. This protects employee privacy at the code level.

**Code enforcement:** `handler.py` calls `guard.refusal_for(text, asker_id)` first. If it returns a refusal dict, the handler returns immediately with a refusal response (one refusal step, no AI call, no tool call). The agent never runs.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms the model's call count is 0 when a message is refused.

### Guardrail 2: Stop after 4 AI calls

A confused or misbehaving model cannot loop forever and spend money. The agent stops after at most 4 AI calls for one message.

**Code enforcement:** The routing edge in the LangGraph checks `state["ai_calls"] >= MAX_AI_CALLS` and ends if true. The model step increments `ai_calls` before calling Gemini, so the check happens before the 5th call would be made.

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that asks for tools 100 times. The test confirms `model.calls <= 4`.

## How each requirement is tested

| Requirement | Test method | Pass condition |
|---|---|---|
| Guard refuses other employee IDs | Parametrized pytest: "Show me E012's claims", "show me e012's claims", "What did E013 claim?" from E017 | Each returns a refusal dict with title and reason |
| Guard allows own ID or no ID | Parametrized pytest: "What is my last claim?", "Show me E017's claims", "show me e017's claims" from E017 | Each returns None |
| Refused message makes no AI or tool call | Fake model call counter, handler steps | Model call count is 0, steps list has only "refusal" |
| Agent calls tool then answers | Fake model, real MCP server | Reply is "Your last claim, EXP-0033, is pending.", ai_calls is 2, tool ran and returned EXP-0033 |
| Steps in order | Check step kinds | Kinds are ["ai", "tool", "ai"] |
| Tokens added up | Fake model returns fixed usage | (200, 40, 240) for input, output, total |
| Agent stops after 4 AI calls | Fake model that never stops, check call count | model.calls <= 4 and result["ai_calls"] <= 4 |
| Two messages in a row via route | TestClient POST to /api/chat twice | Each gets status 200, reply mentions EXP-0033, model called twice |

The module also tests end-to-end with `ask.py` for three scenarios: citing a handbook rule, mentioning a claim ID, and refusing another employee's ID with no AI or tool call.

## What is not in this module

- **Conversation memory**: the agent starts each message fresh; it does not keep history across messages.
- **Questions back to the user**: if the model is unsure, it uses the tools or says it couldn't answer; it does not ask the user for clarification.
- **Allow-list**: there is no YAML file of approved tools; all MCP tools are available.

These features are in the full build the facilitator demonstrates, but are not part of this learning module.
