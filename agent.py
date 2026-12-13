"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """The agent's state: conversation, steps, reply, counts, and passthrough data."""
    conversation: list[types.Content]
    steps: list[dict]
    reply: str
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    # Passthrough for the steps to use (not part of the final return):
    session: ClientSession
    asker_id: str
    tool_calls: list  # Stored by model step for routing edge to check


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model with the conversation so far and the available tools."""
    tools = await list_tools(state["session"])
    result = await call_model(state["conversation"], tools)
    
    # Update conversation with the model's reply
    state["conversation"].append(result["content"])
    
    # Update steps
    state["ai_calls"] += 1
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Update token counts
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Update reply if the model gave text
    if result["text"]:
        state["reply"] = result["text"]
    
    # Store tool calls for the routing edge
    state["tool_calls"] = result["tool_calls"]
    
    return state


async def tool_step_node(state: AgentState) -> AgentState:
    """Call each tool the model requested and add results to the conversation."""
    tool_calls = state["tool_calls"]
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
        except Exception as e:
            result = e
        
        seconds = round(time.time() - start, 2)
        
        # Add to steps
        state["steps"].append(tool_step(call.name, result, seconds))
        
        # Add to tool_results for handler
        state["tool_results"].append({"name": call.name, "data": result})
        
        # Collect for tool_reply
        calls_and_results.append((call, result))
    
    # Add tool results to conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def should_continue(state: AgentState) -> str:
    """Decide whether to call more tools or end: check the call limit and whether tools were requested."""
    # Stop if we've reached the limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Stop if the model didn't ask for tools
    if not state["tool_calls"]:
        return END
    
    # Otherwise, go to the tool step
    return "tools"


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "reply": "",
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "session": session,
        "asker_id": asker_id,
        "tool_calls": [],
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step_node)
    
    # Edges
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", should_continue, {END: END, "tools": "tools"})
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
