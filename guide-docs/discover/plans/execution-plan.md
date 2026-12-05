# Execution Plan - Module 1: Gemini API Call

## Files to Change

### 1. `gemini_client.py`
**What:** Fill in the body of `call_gemini(message_text, system_instruction)` function (currently raises NotImplementedError).

**Changes:**
- Add `@retry` decorator from tenacity above the function (after the existing `@traceable` line) with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- Create Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Measure start time: `start_time = time.time()`
- Call Gemini: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- Extract reply text: `reply = getattr(response, "text", "")` (empty string if missing)
- Extract token counts from `response.usage_metadata`: read `prompt_token_count`, `candidates_token_count`, `total_token_count`, using `getattr()` with default `0` for missing fields
- Measure duration: `duration = time.time() - start_time`
- Return dict with `reply`, `usage_metadata`, and `duration`
- If all retries fail, tenacity will raise the last exception; wrap the function body in try/except to catch and re-raise as `GeminiAPIError("Gemini unavailable after 3 attempts")`

**Lines affected:** Approximately lines 29-31 (the function body)

## Files NOT Changed
- `handler.py` - already calls `call_gemini()` and handles `GeminiAPIError`
- `main.py` - FastAPI server, not touched
- `ask.py` - CLI tool, not touched
- `check.py` - validation script, not touched
- `ui/` - frontend files, not touched
- `tests/test_module1.py` - locked test file
- `pyproject.toml` - dependencies already correct
- `.env` - API keys already set up

## Tests to Write
No new test files needed. All tests are in the locked `tests/test_module1.py`:
- `test_it_returns_the_answer()` - verifies reply field
- `test_it_returns_the_real_token_counts()` - verifies usage_metadata
- `test_it_sends_the_question_and_the_instruction()` - verifies model, contents, config
- `test_it_reports_how_long_the_call_took()` - verifies duration field
- `test_a_failure_is_retried()` - verifies retry on failure
- `test_it_gives_up_after_three_attempts()` - verifies 3 attempts max
- `test_live_gemini_answers()` - calls real Gemini (skipped unless RUN_LIVE=1)

## Tests to Run
1. `uv run pytest tests/test_module1.py` - all tests pass (live skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - prints reply with real token counts
3. `uv run check.py` - all 7 checks pass

## What We Will NOT Do
- Add logging beyond what's already in handler.py
- Change the retry parameters (they're specified in requirements)
- Add token count validation beyond safe fallback to 0
- Modify the @traceable decorator
- Handle conversation history (Module 3)
- Support images or multimodal input (future)
- Add custom error handling for specific HTTP status codes (we retry all exceptions)

## Verification Steps
After implementation:
1. Run tests with fake Gemini client
2. Test with real Gemini API via ask.py
3. Verify token counts are non-zero in real call
4. Run full check.py validation
5. Verify no API keys in staged files
