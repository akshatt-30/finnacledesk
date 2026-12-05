# Requirement Verification Questions - Module 1

## Question 1: Retry behavior on network/transient errors
When Gemini returns a temporary error (like "503 Service Unavailable" or a network timeout), should we retry?

A. Yes, retry all exceptions from the Gemini client  
B. Yes, but only retry specific error types (503, 429, timeouts)  
C. No, fail immediately on any error  
D. Other (please describe)

**Recommended:** A  
**Reason:** The module prompt says "retry when Gemini is busy," and the tests expect any RuntimeError to be retried. Retrying all exceptions makes the desk more reliable for employees.

[Answer]: A

---

## Question 2: Exponential backoff wait times
The module prompt says "wait a little longer each time" with tenacity's `wait_exponential(multiplier=1, min=1, max=4)`. This gives waits of approximately 1s, 2s, 4s. Is this acceptable?

A. Yes, 1-2-4 seconds is good  
B. Use shorter waits (e.g., 0.5-1-2 seconds)  
C. Use longer waits (e.g., 2-4-8 seconds)  
D. Other (please describe)

**Recommended:** A  
**Reason:** The module prompt specifies these exact parameters. It balances quick retry for temporary glitches with enough backoff to let Gemini recover from load spikes.

[Answer]: A

---

## Question 3: Empty response handling
If Gemini returns a response object but the `text` attribute is empty or missing, what should we do?

A. Return an empty string "" for the reply  
B. Raise GeminiAPIError("No reply from Gemini")  
C. Retry the call  
D. Other (please describe)

**Recommended:** A  
**Reason:** The docstring says `reply: the answer's text ("" if there is none)`, and handler.py checks for empty replies. An empty reply is valid; the desk will show it to the employee.

[Answer]: A

---

## Question 4: Duration measurement scope
Should the `duration` field include only the final successful call, or the total time including all retries?

A. Total time including all retries  
B. Only the final successful call  
C. Average time per attempt  
D. Other (please describe)

**Recommended:** A  
**Reason:** The docstring says "the seconds the call took, including any retries." This gives employees and LangSmith the true cost of the interaction.

[Answer]: A

---

## Question 5: Token count validation
Should we validate that the token counts from Gemini are present and non-negative before returning them?

A. Yes, raise GeminiAPIError if any count is missing or negative  
B. No, trust Gemini's response and return whatever we get  
C. Yes, but substitute 0 for missing counts instead of failing  
D. Other (please describe)

**Recommended:** B  
**Reason:** The module prompt says "Read the token counts from the response... Never estimate or invent them." If Gemini sends unusual counts, we should report them as-is so LangSmith gets the truth.

[Answer]: C

---

## Assumptions

1. **API Key Security:** The key is already in `.env` and loaded by `load_dotenv()` at the top of gemini_client.py. We only need to read it with `os.getenv("GEMINI_API_KEY")`.

2. **Model Name:** `MODEL_NAME = "gemini-3.5-flash-lite"` is given and correct. We use it as-is.

3. **LangSmith Integration:** The `@traceable` decorator is given and works. We only need to return a dict with `usage_metadata` containing `input_tokens`, `output_tokens`, and `total_tokens` matching the keys that LangSmith expects.

4. **Error Message:** When all 3 attempts fail, the GeminiAPIError message should be short and friendly (e.g., "Gemini unavailable after 3 attempts") since handler.py shows it to employees indirectly.

5. **Testing:** The fake client in test_module1.py simulates the real `genai.Client` structure, so if tests pass with the fake, the real call will work the same way.
