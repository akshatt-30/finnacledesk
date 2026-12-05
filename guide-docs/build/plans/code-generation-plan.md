# Code Generation Plan - Module 1: Gemini API Call

## Overview
Implement the `call_gemini()` function body in `gemini_client.py` with retry logic, Gemini API call, and token reporting.

## Steps

### Step 1: Add retry decorator
- [x] Import `retry` from tenacity at the top (already imported, verify it's there)
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator above the function, right after the `@traceable` line
- [x] This decorator wraps the function so tenacity handles retries automatically when exceptions are raised

**Why:** Tenacity's @retry decorator intercepts exceptions and retries the whole function. We specify 3 attempts max with exponential backoff (1s, 2s, 4s).

### Step 2: Wrap function body with error handling
- [x] Add try/except block around the entire function body
- [x] Catch all exceptions in the except block
- [x] Re-raise as `GeminiAPIError("Gemini unavailable after 3 attempts")`

**Why:** After 3 failed attempts, tenacity raises the last exception. We catch it and convert to GeminiAPIError so handler.py can show a friendly message to employees.

### Step 3: Measure start time
- [x] Add `start_time = time.time()` as the first line in the try block

**Why:** We need to measure total duration including all retries, so we capture the start time before making any calls.

### Step 4: Create Gemini client
- [x] Add `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`

**Why:** The Gemini SDK requires a Client instance with our API key. The key comes from the .env file via os.getenv().

### Step 5: Call Gemini API
- [x] Add `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`

**Why:** This is the actual API call. We pass the model name (given constant), the employee's message, and the system instruction that sets the desk's persona.

### Step 6: Extract reply text
- [x] Add `reply = getattr(response, "text", "")`

**Why:** We read the text attribute from the response. If it's missing or empty, getattr returns "" as the default, which is what the docstring specifies.

### Step 7: Extract token counts
- [x] Add `usage = response.usage_metadata` to get the metadata object
- [x] Add `input_tokens = getattr(usage, "prompt_token_count", 0)`
- [x] Add `output_tokens = getattr(usage, "candidates_token_count", 0)`
- [x] Add `total_tokens = getattr(usage, "total_token_count", 0)`

**Why:** We read the three token counts from usage_metadata. Using getattr with default 0 handles missing fields safely without crashing or making up numbers.

### Step 8: Measure duration
- [x] Add `duration = time.time() - start_time`

**Why:** We calculate elapsed time from start to now. This includes the API call time plus any retry waits.

### Step 9: Return the result dict
- [x] Build and return dict with three keys:
  - `"reply": reply`
  - `"usage_metadata": {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}`
  - `"duration": duration`

**Why:** This is the contract specified in the docstring. handler.py expects exactly these keys and structure.

### Step 10: Remove the NotImplementedError
- [x] Delete the line `raise NotImplementedError("Module 1: fill in call_gemini()")`

**Why:** This placeholder raises an error. Once we have the real implementation, we remove it.

## Verification After Each Step
- After Step 2-10 complete: Run `uv run pytest tests/test_module1.py` to verify all tests pass
- After tests pass: Run `uv run ask.py "What is FinnacleDesk?" --as E012` to test with real Gemini
- After ask.py works: Run `uv run check.py` to verify all 7 checks pass

## Code Style Notes
- Use existing imports (time, os, genai, types, tenacity decorators) - all already at the top
- Match existing logging style (the logger is defined but we don't add new log statements)
- Keep the @traceable decorator exactly as-is on its own line
- Maintain 4-space indentation
- Keep docstring unchanged
