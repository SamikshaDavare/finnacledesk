"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state as it moves through the graph."""
    conversation: list  # list of types.Content objects
    tools: list  # available MCP tools
    session: ClientSession  # MCP session for tool calls
    asker_id: str  # who is asking (for tool metadata)
    reply: str  # the model's final text answer
    steps: list  # "What I did" entries in order
    ai_calls: int  # count of AI calls made
    input_tokens: int  # sum of input tokens
    output_tokens: int  # sum of output tokens
    total_tokens: int  # sum of total tokens
    tool_results: list  # list of {"name": str, "data": any} dicts


async def model_step(state: State) -> State:
    """Call the AI model with the current conversation and tools."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Append the model's reply to the conversation
    state["conversation"].append(result["content"])
    
    # Increment AI call count
    state["ai_calls"] += 1
    
    # Record this AI step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Accumulate token counts
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # If the model gave a text reply (not just tool calls), save it
    if result["text"]:
        state["reply"] = result["text"]
    
    return state


async def tool_step(state: State) -> State:
    """Call the tools the model requested."""
    # Get the tool calls from the last message (the model's latest reply)
    last_message = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    # Call each tool
    calls_and_results = []
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            result = e
        seconds = time.time() - start
        
        # Record this tool step
        state["steps"].append(make_tool_step(call.name, result, seconds))
        
        # Save the tool result
        state["tool_results"].append({"name": call.name, "data": result})
        
        # Collect for the tool reply message
        calls_and_results.append((call, result))
    
    # Create the tool reply message for the conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def should_continue(state: State) -> str:
    """Decide whether to call more tools, or end."""
    # Stop if we've reached the max AI calls
    if state["ai_calls"] >= MAX_AI_CALLS:
        return "end"
    
    # Check if the last message has tool calls
    last_message = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_message.parts)
    
    if has_tool_calls:
        return "tools"
    else:
        return "end"


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text answer ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get available tools
    tools = await list_tools(session)
    
    # Create initial message
    initial_message = types.Content(role="user", parts=[types.Part(text=text)])
    
    # Build initial state
    initial_state: State = {
        "conversation": [initial_message],
        "tools": tools,
        "session": session,
        "asker_id": asker_id,
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
    }
    
    # Build the StateGraph
    graph = StateGraph(State)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step)
    
    # Add edges
    graph.add_edge(START, "model")
    graph.add_conditional_edges(
        "model",
        should_continue,
        {
            "tools": "tools",
            "end": END,
        }
    )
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
