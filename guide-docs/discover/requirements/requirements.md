# Requirements - Module 3b: Guard and Agent

## Goal
Add two guardrails to FinnacleDesk: one that refuses questions about other employees' claims before they reach the AI, and one that stops the AI agent after 4 calls to prevent runaway costs. The guard blocks unauthorized data access in code (a prompt can be bypassed; code cannot). The agent uses LangGraph to let the AI model decide which tools to call, call them, and answer from their results.

## Functional Requirements

### FR1: Guard refuses other employees' staff IDs
The guard function `guard.refusal_for(text, asker_id)` searches the message text for staff IDs in the pattern E + 3 digits (for example E012, e012), case-insensitive. If the message contains any staff ID that does not match the asker's own ID, the guard returns a refusal dict with `{"title": "Access not allowed", "reason": "You can only view your own expense claims. For questions about another employee's claims, please contact the Finance team."}`. Otherwise it returns `None` and the message continues to the agent.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a refusal. `guard.refusal_for("What is my last claim?", "E017")` returns `None`. `guard.refusal_for("Show me E017's claims", "E017")` returns `None` (asker's own ID is allowed).

### FR2: Agent loop with tool calls
The agent function `agent.answer(session, text, asker_id)` builds a LangGraph `StateGraph` with three parts: a model step that calls Gemini and may request tools, a tool step that calls the requested MCP tools, and a routing edge that sends work back to the model after tool calls or ends after the model's answer. The agent tracks the conversation (Gemini's Content objects), the steps in order, tool results, token usage, and AI call count.

**Test:** A message "What is the status of my last claim?" from E017 produces steps in order: AI call 1, tool call (get_my_expense_claims), AI call 2 (answer). The reply mentions EXP-0033. `result["ai_calls"]` is 2.

### FR3: Agent stops after 4 AI calls
The agent counts each call to `call_model()`. If `ai_calls` reaches `MAX_AI_CALLS` (4), the routing edge ends the graph, even if the model is still asking for tools. This prevents a confused model from looping and spending money.

**Test:** A fake model that requests tools 100 times is stopped after 4 AI calls. `result["ai_calls"] <= 4` is true.

### FR4: Steps in order
The agent returns its steps (the "What I did" lines) in the order they happened: each AI call and each tool call. Steps are built with `ai_step(number, result)` and `tool_step(name, result, seconds)` from `model_tools.py`.

**Test:** After one tool request loop, the steps list is `[{"kind": "ai", ...}, {"kind": "tool", ...}, {"kind": "ai", ...}]`.

## Guardrails (what must never happen, enforced in code)

### G1: A refused message never reaches the AI model
The guard runs in `handler.py` before `agent.answer()` is called. If the guard returns a refusal, the handler returns immediately with a refusal step. No AI call, no tool call, no token cost. The test checks that `model.calls == 0` after a refused message.

**How enforced:** `handler.py` already has the check in place: `refusal = guard.refusal_for(text, asker_id); if refusal: return _refusal(...)`. The guard only needs to implement the staff ID pattern check correctly.

### G2: The agent stops after MAX_AI_CALLS, even if the model keeps requesting tools
The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` and ends the graph if true. This check happens after every model call, before any tool call.

**How enforced:** The routing function (the conditional edge after the model step) returns `END` when `ai_calls >= MAX_AI_CALLS or not tool_calls`. LangGraph will not invoke the tool step if the edge chooses `END`.

### G3: Tool errors do not crash the agent
If `call_tool()` raises an exception, the tool step catches it, records the error in `tool_results`, passes it to the model in the next turn (via `tool_reply()`), and continues. The model can then try another tool or give a partial answer.

**How enforced:** The tool step wraps each `call_tool()` in a try/except block. `tool_reply()` accepts exceptions and formats them as `{"error": str(exception)}` in the function response.

## How each requirement will be tested

1. **Guard behavior:** Unit tests in `test_module3b.py` check `guard.refusal_for()` with various inputs (another ID, no ID, own ID). The refused message test checks that `model.calls == 0` and steps show only a refusal.

2. **Agent loop:** The test uses a fake model that requests `get_my_expense_claims` once, then answers. It checks the reply text, `ai_calls == 2`, tool results contain the claims, and steps are in order.

3. **4-call limit:** The test installs a fake model that never stops requesting tools (100 turns). It checks `model.calls <= 4` after the agent returns.

4. **Real calls through ask.py:** The success criteria run `ask.py` with real messages to check that FIN-001 is cited, EXP-0033 is mentioned, and refused messages show no AI or tool call.

5. **Full system check:** `uv run check.py` runs all validation, including the chat route with TestClient.
