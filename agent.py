"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict, total=False):
    """State tracked through the agent loop."""
    conversation: list[types.Content]  # Gemini's Content objects
    steps: list[dict]  # What I did lines in order
    tool_results: list[dict]  # Each tool call's name and data
    ai_calls: int  # Count of model calls
    input_tokens: int  # Sum of input tokens
    output_tokens: int  # Sum of output tokens
    total_tokens: int  # Sum of total tokens
    reply: str  # Final answer text
    # Additional fields for passing data between steps
    tools: list[dict]  # Available MCP tools
    session: ClientSession  # MCP session
    asker_id: str  # Who is asking
    tool_calls: list  # Tool calls requested by the model


async def model_step(state: AgentState) -> AgentState:
    """Call the model with the current conversation and tools."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Append the model's content to conversation
    conversation = state["conversation"] + [result["content"]]
    
    # Update counts and tokens
    ai_calls = state["ai_calls"] + 1
    input_tokens = state["input_tokens"] + result["usage_metadata"]["input_tokens"]
    output_tokens = state["output_tokens"] + result["usage_metadata"]["output_tokens"]
    total_tokens = state["total_tokens"] + result["usage_metadata"]["total_tokens"]
    
    # Add the AI step
    steps = state["steps"] + [ai_step(ai_calls, result)]
    
    # Extract reply text if present
    reply = result["text"] if result["text"] else state["reply"]
    
    return {
        **state,
        "conversation": conversation,
        "ai_calls": ai_calls,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "steps": steps,
        "reply": reply,
        "tool_calls": result["tool_calls"],
    }


async def tool_step(state: AgentState) -> AgentState:
    """Call the requested tools and add results to conversation."""
    session = state["session"]
    asker_id = state["asker_id"]
    tool_calls = state["tool_calls"]
    
    calls_and_results = []
    tool_results = list(state["tool_results"])
    steps = list(state["steps"])
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, call.name, call.args, asker_id)
            tool_results.append({"name": call.name, "data": result})
            calls_and_results.append((call, result))
            error = None
        except Exception as e:
            tool_results.append({"name": call.name, "data": None})
            calls_and_results.append((call, e))
            error = e
        
        elapsed = time.time() - start
        steps.append(make_tool_step(call.name, error if error else result, elapsed))
    
    # Build the tool reply message for Gemini
    reply_content = tool_reply(calls_and_results)
    conversation = state["conversation"] + [reply_content]
    
    return {
        **state,
        "conversation": conversation,
        "tool_results": tool_results,
        "steps": steps,
    }


def should_continue(state: AgentState) -> str:
    """Decide whether to call tools or end."""
    tool_calls = state.get("tool_calls", [])
    ai_calls = state["ai_calls"]
    
    if tool_calls and ai_calls < MAX_AI_CALLS:
        return "tools"
    return END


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
    # Get available tools
    tools = await list_tools(session)
    
    # Build initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "tool_results": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "reply": "",
        "tools": tools,
        "session": session,
        "asker_id": asker_id,
        "tool_calls": [],
    }
    
    # Build the graph
    builder = StateGraph(AgentState)
    builder.add_node("model", model_step)
    builder.add_node("tools", tool_step)
    builder.set_entry_point("model")
    builder.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    builder.add_edge("tools", "model")
    
    # Compile and run
    graph = builder.compile()
    final_state = await graph.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
