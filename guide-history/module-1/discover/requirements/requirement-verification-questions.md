# Requirements Verification Questions - Module 1

## Question 1: Response when no text is returned
When Gemini returns a response but the `text` field is empty or missing, what should `call_gemini()` return?

A. Return empty string "" for reply field (recommended)  
B. Raise GeminiAPIError  
C. Return a default message like "No response"  
D. Other (please describe)

**Why A:** The docstring says "reply: the answer's text ("" if there is none)", so an empty string keeps the function simple and lets the caller decide what to do.

[Answer]:The docstring says "reply: the answer's text ("" if there is none)", so an empty string keeps the function simple and lets the caller decide what to do

---

## Question 2: What exceptions trigger a retry?
Which exceptions from Gemini should trigger a retry?

A. Any exception at all (recommended)  
B. Only network-related exceptions (like timeouts, 503s)  
C. Only specific Gemini API errors  
D. Other (please describe)

**Why A:** The module's goal is reliability. If anything goes wrong (network, rate limit, temporary Gemini issue), retrying is safer than failing immediately. After 3 attempts, we raise GeminiAPIError anyway.

[Answer]:The module's goal is reliability. If anything goes wrong (network, rate limit, temporary Gemini issue), retrying is safer than failing immediately. After 3 attempts, we raise GeminiAPIError anyway.

---

## Question 3: Retry decorator placement
Where should the tenacity retry decorator go?

A. Around the whole function including the timer (recommended)  
B. Around only the Gemini API call, inside the function  
C. Create a separate inner function with the decorator  
D. Other (please describe)

**Why A:** The duration should include all retry waits (the user waited that long for an answer), and decorating the whole function is simplest and matches the test expectations.

[Answer]:The duration should include all retry waits (the user waited that long for an answer), and decorating the whole function is simplest and matches the test expectations.

---

## Question 4: Error message in GeminiAPIError
When all 3 attempts fail, what message should the GeminiAPIError contain?

A. A short generic message like "Failed after 3 attempts" (recommended)  
B. The last exception's details  
C. A list of all 3 errors  
D. Other (please describe)

**Why A:** The task says "raise GeminiAPIError with a short message", and handler.py shows the user a friendly message anyway. Including exception details could leak information.

[Answer]:he task says "raise GeminiAPIError with a short message", and handler.py shows the user a friendly message anyway. Including exception details could leak information.

---

## Question 5: LangSmith usage_metadata format
The function returns a dict with usage_metadata. What keys should this dict contain?

A. {"input_tokens": N, "output_tokens": N, "total_tokens": N} (recommended)  
B. {"prompt_token_count": N, "candidates_token_count": N, "total_token_count": N}  
C. Both formats  
D. Other (please describe)

**Why A:** The test checks for `usage_metadata` with keys "input_tokens", "output_tokens", "total_tokens". The docstring confirms this. We read Gemini's response fields (`prompt_token_count`, etc.) but map them to the return format the caller expects.

[Answer]:The test checks for `usage_metadata` with keys "input_tokens", "output_tokens", "total_tokens". The docstring confirms this. We read Gemini's response fields (`prompt_token_count`, etc.) but map them to the return format the caller expects.

---

## Question 6: Timing measurement
Should the duration include the time taken by retries?

A. Yes, include all retry waits and attempts (recommended)  
B. No, only the successful call  
C. Average across all attempts  
D. Other (please describe)

**Why A:** From the user's point of view, they waited for the total time including retries. The test expects one duration value, and including retries gives an honest picture of response time.

[Answer]:A. Yes, include all retry waits and attempts (recommended)

---

## Assumptions

1. **Environment variable present:** We assume `GEMINI_API_KEY` exists in `.env` when the function is called in production. The function will fail if it's missing, which is correct behavior.

2. **Response structure:** We assume Gemini's response object has a `.text` attribute for the answer and a `.usage_metadata` object with `prompt_token_count`, `candidates_token_count`, and `total_token_count` attributes.

3. **Model name:** We use the given `MODEL_NAME` constant ("gemini-3.5-flash-lite") as-is, without checking if it's valid.

4. **LangSmith tracing:** The `@traceable` decorator is already in place and configured. We just need to return the right dictionary structure for it to read.

5. **No logging of sensitive data:** We will not log the API key or the full request/response contents, only high-level events (like "calling Gemini" or "retry attempt").
