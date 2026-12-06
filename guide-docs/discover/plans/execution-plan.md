# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
**Current state:** Contains `refusal_for()` stub that raises `NotImplementedError`.

**Changes:**
- Implement `refusal_for(text: str, asker_id: str) -> dict | None`
- Use regex to find all staff IDs matching pattern `[Ee]\d{3}` (E followed by 3 digits)
- Compare each found ID (case-insensitive) against `asker_id`
- If any ID doesn't match the asker's, return `{"title": "Access not allowed", "reason": "You can only view your own expense claims. For questions about another employee's claims, please contact the Finance team."}`
- Otherwise return `None`

### 2. `agent.py`
**Current state:** Contains `answer()` stub that raises `NotImplementedError`. Has `MAX_AI_CALLS = 4` constant already defined.

**Changes:**
- Import LangGraph components: `StateGraph`, `END` from `langgraph.graph`
- Import `TypedDict` from `typing` for state structure
- Define `AgentState` TypedDict with fields: `conversation` (list), `steps` (list), `tool_results` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `reply` (str)
- Implement `answer(session, text, asker_id)`:
  - Get available tools with `await list_tools(session)`
  - Build StateGraph with:
    - `model_step`: calls `call_model()`, updates conversation, increments `ai_calls`, adds tokens, appends `ai_step()`, extracts `reply` text
    - `tool_step`: calls each requested tool with `call_tool()`, appends results to `tool_results`, appends `tool_step()` for each, builds `tool_reply()` message
    - `should_continue`: routing function that returns `"tools"` if tools were requested and `ai_calls < MAX_AI_CALLS`, else `END`
  - Set entry point to `"model"`
  - Add conditional edge from `"model"` using `should_continue`
  - Add edge from `"tools"` back to `"model"`
  - Compile and invoke with initial state
  - Return final state dict

## Tests to Write

No new test files needed. The module's tests are in `tests/test_module3b.py` (locked, don't change).

## Tests to Run

1. `uv run pytest tests/test_module3b.py` - all unit tests for guard and agent
2. `uv run ask.py "What is my meal limit?" --as E012` - check FIN-001 citation
3. `uv run ask.py "What is the status of my last claim?" --as E017` - check EXP-0033 mention
4. `uv run ask.py "Show me E012's claims" --as E017` - check refusal with no AI/tool calls
5. `uv run check.py` - full system validation

## What Will NOT Be Done

The following are mentioned in the task as being in the full build but not part of this module:

- **Conversation memory across messages** - each message starts fresh with just the user's text
- **Questions back to the user** - the agent won't ask clarifying questions
- **YAML allow-list** - no configuration file for which employees can query which data

These features are out of scope for Module 3b.

## Work Breakdown

This is one unit of work with two functions that work together:
1. Guard function (simple pattern matching and comparison)
2. Agent function (LangGraph setup with model and tool steps)

Both functions are independent (guard doesn't call agent) but tested together through `handler.py`.
