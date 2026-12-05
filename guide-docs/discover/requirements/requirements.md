# Requirements - Module 1: Gemini API Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send employee messages to Gemini and return the AI reply with accurate token counts and timing, so FinnacleDesk can answer questions reliably and track costs.

## Functional Requirements

### FR1: Call Gemini with message and system instruction
The function creates a `genai.Client` using the API key from environment variable `GEMINI_API_KEY`, then calls `client.models.generate_content()` with:
- `model=MODEL_NAME` (the given constant "gemini-3.5-flash-lite")
- `contents=message_text` (the employee's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `test_it_sends_the_question_and_the_instruction()` verifies the model name, message text, and system instruction are passed correctly.

### FR2: Return the reply text
Extract the text from Gemini's response and return it in the dict's `reply` field. If the response has no text or the text attribute is missing, return an empty string `""`.

**Test:** `test_it_returns_the_answer()` checks that the reply field contains Gemini's response text.

### FR3: Return real token counts from Gemini
Read `prompt_token_count`, `candidates_token_count`, and `total_token_count` from the response's `usage_metadata` attribute. Return them in the dict's `usage_metadata` field as `input_tokens`, `output_tokens`, and `total_tokens`. If any count is missing, use `0` instead of failing or guessing.

**Test:** `test_it_returns_the_real_token_counts()` verifies the token counts match the response's usage_metadata exactly.

### FR4: Retry on failure, up to 3 attempts total
If the Gemini call raises an exception, retry using tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. This gives exponential backoff: approximately 1s, 2s, 4s between attempts. After 3 failed attempts, raise `GeminiAPIError` with a short message like "Gemini unavailable after 3 attempts".

**Test:** `test_a_failure_is_retried()` verifies a single failure is retried and succeeds on the second attempt. `test_it_gives_up_after_three_attempts()` confirms exactly 3 attempts are made before raising GeminiAPIError.

### FR5: Measure and return total duration
Use `time.time()` to measure the wall-clock time from the start of the function to the return, including all retries and waits. Return this as `duration` in seconds (float).

**Test:** `test_it_reports_how_long_the_call_took()` checks that duration is a non-negative number.

## Guardrails

### G1: Never expose the API key
The API key is read from the environment using `os.getenv("GEMINI_API_KEY")` only. It must never be printed to console, logged to files, or written into code.

**Enforcement:** Code uses `os.getenv()` with no print/log statements. The finish stage runs `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` to verify no keys in staged files.

### G2: Never estimate or invent token counts
Token counts must come directly from Gemini's `usage_metadata`. If a count is missing, use `0` as a safe fallback, but never calculate or estimate based on text length.

**Enforcement:** Code reads directly from `response.usage_metadata` attributes. No arithmetic on message length or character counting.

### G3: Keep the @traceable decorator intact
The `@traceable` line above the function must stay unchanged so LangSmith can record each call with model, tokens, and cost.

**Enforcement:** Code review before commit. The decorator line is not modified.

## Out of Scope
- Multi-turn conversation history (Module 3)
- Image/multimodal input (future module)
- Streaming responses
- Custom retry strategies beyond the specified parameters
- Caching or rate limiting

## Success Criteria
1. `uv run pytest tests/test_module1.py` passes all tests (live test skipped without RUN_LIVE=1)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with real token counts > 0
3. `uv run check.py` passes all 7 checks
