# Module 3b: Requirements verification questions

These questions clarify the guard and the agent's behavior. Each has options A to D and an `[Answer]:` line for your response.

---

## Question 1: Staff ID matching

The guard must refuse messages naming another employee's staff ID. Staff IDs in FinnacleDesk are uppercase (E012, E017) but people might type them in lower case (e012, e017). Should the guard:

**A) Match only uppercase IDs (E012)**  
**B) Match both uppercase and lowercase (E012, e012)** ← Recommended  
**C) Match only the exact format in employees.csv**  
**D) Other (please describe)**

*Recommended B because real users type casually. The guard needs to catch both "Show me E012's claims" and "show me e012's claims".*

[Answer]:  — Match both uppercase and lowercase IDs. Use a case-insensitive pattern matching the letter E followed by exactly 3 or 4 digits as a whole word.

---

## Question 2: Partial ID matches

If a message says "E01" or "E0123", should the guard:

**A) Refuse if it looks like a staff ID (starts with E and has digits)** ← Recommended  
**B) Refuse only if it exactly matches a known employee ID from employees.csv**  
**C) Let them through (not an exact match)**  
**D) Other (please describe)**

*Recommended A for simplicity: a regex pattern like `E\d{3}` (E followed by three digits) is enough. We don't need to check employees.csv because the goal is to protect employee privacy before the AI call, and a staff-ID-shaped string is enough of a signal.*

[Answer]:A — Refuse messages containing a staff-ID-shaped pattern matching E followed by 3 or 4 digits, case-insensitively, as a whole word. Do not require checking employees.csv.

---

## Question 3: Multiple IDs in one message

If a message mentions several staff IDs, such as "Compare E012 and E017's claims", should the guard:

**A) Refuse if any ID in the message is not the asker's** ← Recommended  
**B) Refuse only if all IDs are other employees'**  
**C) Allow it if the asker's ID is mentioned too**  
**D) Other (please describe)**

*Recommended A for the strictest privacy rule: if the message names any other employee, refuse it.*

[Answer]:  A — Refuse if any staff ID in the message is not the asker's own ID. Allow the message only when all mentioned IDs belong to the requester.

---

## Question 4: Agent loop termination

The agent stops after `MAX_AI_CALLS = 4` AI calls for one message. If the model never returns a final answer (keeps asking for tools), should the agent:

**A) Return an empty reply ("") and stop** ← Recommended  
**B) Return "I couldn't find an answer" and stop**  
**C) Return the last tool result as text**  
**D) Other (please describe)**

*Recommended A because the success criteria say the reply is "" if the agent stops at the limit without an answer. The handler then uses `FINANCE_TEAM_REPLY`.*

[Answer]: A — Return an empty reply ("") and stop when the maximum of 4 AI calls is reached without a final answer. The handler.py will convert the empty reply into the Finance Team fallback message.

---

## Question 5: LangGraph state structure

The agent's LangGraph state needs to hold the conversation, the steps, the reply, and the token counts. Should the state be:

**A) A TypedDict with keys: conversation (list of Content), steps (list), reply (str), ai_calls (int), tokens (dict)** ← Recommended  
**B) A Pydantic model**  
**C) A plain dict with dynamic keys**  
**D) Other (please describe)**

*Recommended A because LangGraph 1.2.16 works well with TypedDict, and it's clear what keys each node reads and writes.*

[Answer]:A) A — Use a TypedDict containing conversation (list of Content), steps (list), reply (str), ai_calls (int), tokens (dict), and tool_results (list). Preserve all state throughout the agent workflow so no information is lost.---

## Question 6: When to stop calling tools

The routing edge decides whether to call more tools or end. It should end when:

**A) The model's reply has no tool_calls, OR ai_calls >= MAX_AI_CALLS** ← Recommended  
**B) The model's reply has text (even if it also asks for tools)**  
**C) Any tool call fails**  
**D) Other (please describe)**

*Recommended A: end either when the model gives a final text answer (no tool requests), or when the call limit is reached.*

[Answer]:The routing edge runs immediately after the model step and checks the model's tool_calls and ai_calls count. If tool_calls exist and ai_calls is less than MAX_AI_CALLS (4), route to the tool step. Otherwise, end the workflow. After the tool step, always return to the model step. The routing edge must not modify state

---

## Assumptions

Based on the given files and tests, I am assuming:

1. **Staff IDs are always three digits after E** (E012, E017) based on the test examples and employees.csv.
2. **The asker's own ID in a message is not a refusal** ("Show me E017's claims" from E017 is allowed).
3. **The agent keeps the full conversation (user message, model replies, tool results) in Gemini's Content format** so each AI call builds on the last.
4. **Tool results are collected in `tool_results` as a list of `{"name": tool name, "data": result}`** as shown in `handler.py`'s `_add_citations()`.
5. **Steps are appended in order** (each AI call and each tool call) so the chat page can show "What I did" in sequence.
6. **The model is called through `call_model(contents, tools)`** with the conversation so far, and tools are called through `call_tool(session, name, arguments, asker_id)`.

If any of these assumptions are wrong, please let me know before I write the requirements.
