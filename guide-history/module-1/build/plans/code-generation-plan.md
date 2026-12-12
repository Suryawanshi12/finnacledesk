# Code Generation Plan - Module 1

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` with working code that calls Gemini, retries on failure, and returns the answer with token counts.

## Steps

### Step 1: Add the retry decorator
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` above the function definition (below the existing `@traceable` line)
- This makes tenacity automatically retry the whole function up to 3 times with exponential backoff (1s, then up to 4s)

### Step 2: Start timing
- [x] Record the start time using `time.time()` at the beginning of the function body
- We'll subtract this from the end time to get the duration in seconds

### Step 3: Create the Gemini client
- [x] Create a client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- The key comes from the environment (loaded by `load_dotenv()` at the top of the file)

### Step 4: Call generate_content
- [x] Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- This sends the employee's question to Gemini with the system instruction

### Step 5: Extract the reply text
- [x] Get the text from the response: `reply = response.text if response.text else ""`
- Use empty string if no text is returned, as the docstring specifies

### Step 6: Extract token counts
- [x] Read the counts from `response.usage_metadata`:
  - `prompt_token_count` → map to `input_tokens`
  - `candidates_token_count` → map to `output_tokens`
  - `total_token_count` → map to `total_tokens`
- Create a dict: `{"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`

### Step 7: Calculate duration
- [x] Record the end time and calculate: `duration = time.time() - start_time`
- This includes any retry waits that happened

### Step 8: Return the result
- [x] Return a dict with three keys:
  - `"reply"`: the text from step 5
  - `"usage_metadata"`: the token dict from step 6
  - `"duration"`: the time from step 7

### Step 9: Handle retry exhaustion
- [x] The `@retry` decorator will raise a `tenacity.RetryError` after 3 failed attempts
- Catch this exception and re-raise as `GeminiAPIError("Failed after 3 attempts")`
- Use a try-except around the main body, or use tenacity's `retry_error_callback`

## Technical Notes

**Why the retry decorator goes on the whole function:** The duration needs to include retry waits (the user waited that long), and decorating the function is simpler than creating an inner function.

**Why we map token count names:** Gemini returns `prompt_token_count`, but the tests and LangSmith expect `input_tokens`. We read Gemini's field names and return the format our caller needs.

**Why we don't log the key or response:** The key is sensitive, and response contents could include employee data. We only log high-level events like "Calling Gemini."

**Exception handling:** Any exception during the Gemini call triggers a retry. After 3 attempts, we convert tenacity's `RetryError` into our custom `GeminiAPIError` so `handler.py` can show a friendly message.

## Verification After Code

Once the code is written, verify:
1. The `@traceable` decorator is still above the function (not removed)
2. The `@retry` decorator is added below `@traceable`
3. All imports needed are already at the top of the file (no new imports)
4. No API key is printed, logged, or hardcoded
5. The function signature and docstring are unchanged
