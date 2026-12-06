# Requirement Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
The guard needs to find staff IDs in messages. Staff IDs follow the pattern E012 or e012 (letter E + 3 digits, case-insensitive).

Should the guard also catch variations like:
- **A) Only E + exactly 3 digits (E012, e012)** *(Recommended: matches the examples given)*
- B) E + any number of digits (E12, E0123)
- C) Any letter + 3 digits (A012, B123)
- D) Other (please describe)

**Why A:** The task examples show E012 and e012, suggesting the pattern is specifically E followed by three digits.

[Answer]: A

---

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs, for example "Compare E012's claims with E017's":

Should the guard:
- **A) Refuse if ANY staff ID doesn't match the asker's** *(Recommended: safest approach)*
- B) Refuse only if ALL staff IDs are different from the asker's
- C) Refuse only if the first staff ID doesn't match
- D) Other (please describe)

**Why A:** The guardrail says "a question about another employee's claims is refused", so any mention of another employee should trigger refusal.

[Answer]: A

---

## Question 3: Refusal message wording
When the guard refuses a message, what should the title and reason say?

- A) Technical: title "Unauthorized access", reason "You can only view your own claims"
- **B) Plain and helpful: title "Access not allowed", reason "You can only view your own expense claims. For questions about another employee's claims, please contact the Finance team."** *(Recommended: student-facing language)*
- C) Brief: title "Not allowed", reason "Own claims only"
- D) Other (please describe)

**Why B:** The workflow says "plain, complete English" and the desk serves employees, so the message should be clear and suggest what to do instead.

[Answer]: B

---

## Question 4: Agent state structure
The agent needs to track conversation history, tool results, usage metrics, and steps. 

Should the state be:
- **A) A TypedDict with fields: conversation (list of Content), steps (list), tool_results (list), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), reply (str)** *(Recommended: type-safe and matches test expectations)*
- B) A plain dict built incrementally
- C) A Pydantic model
- D) Other (please describe)

**Why A:** TypedDict gives type hints without runtime overhead, and the test file shows the expected return structure with these exact fields.

[Answer]: A

---

## Question 5: Routing logic after model call
After the model returns, the agent needs to decide: call tools, or end?

The edge should end when:
- **A) The model returned text without tool calls, OR ai_calls >= MAX_AI_CALLS** *(Recommended: covers both end conditions)*
- B) Only when the model returned text without tool calls
- C) Only when ai_calls >= MAX_AI_CALLS
- D) Other (please describe)

**Why A:** The agent should stop if the model gives an answer (no more tools requested), or if the limit is reached to prevent runaway costs.

[Answer]: A

---

## Question 6: Tool call error handling
If a tool call fails (for example the MCP server returns an error):

Should the agent:
- **A) Pass the error back to the model as a function response, let it try again or answer with what it knows** *(Recommended: resilient, model can recover)*
- B) Stop immediately and return an error to the user
- C) Retry the same tool call once
- D) Other (please describe)

**Why A:** `model_tools.py` has `tool_step()` that handles errors, and `tool_reply()` accepts exceptions. Passing the error to the model lets it decide whether to try another approach or give a partial answer.

[Answer]: A

---

## Assumptions

1. **Staff ID format:** Based on the task examples (E012, e012) and test file, staff IDs are the letter E (case-insensitive) followed by exactly 3 digits.

2. **Case-insensitive matching:** The test shows both "E012" and "e012", so the guard should catch both.

3. **Guard runs first:** `handler.py` already calls `guard.refusal_for()` before `agent.answer()`, so the guard doesn't need to check anything else—just pattern-match staff IDs.

4. **Agent uses helpers:** `model_tools.py` provides `list_tools()`, `call_model()`, `call_tool()`, `tool_reply()`, `ai_step()`, and `tool_step()`. The agent should use these rather than calling Gemini or MCP directly.

5. **LangGraph version:** The pinned version is `langgraph==1.2.16`. This version uses `StateGraph`, nodes, and edges as the task describes.

6. **No conversation memory across messages:** The task says "Conversation memory...are in the full build...not part of this module", so each message is independent—the conversation starts fresh with just the user's text.
