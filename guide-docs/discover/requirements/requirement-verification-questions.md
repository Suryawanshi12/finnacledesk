# Module 2: Requirement Verification Questions

## Question 1: Rule text boundaries
When splitting the handbook into rules, a rule's text should run from the end of its heading to:

A. The start of the next rule heading (recommended)  
B. The end of the document (for the last rule only)  
C. The next blank line  
D. Other (please describe)

**Recommendation:** A — This ensures each rule contains only its own content, preventing rules from swallowing the next one's text. The task description explicitly states "A rule's text runs from the end of its heading to the start of the next heading."

[Answer]:This ensures each rule contains only its own content, preventing rules from swallowing the next one's text. The task description explicitly states "A rule's text runs from the end of its heading to the start of the next heading."

---

## Question 2: Score calculation from cosine distance
Chroma returns cosine distance values. To convert this to a 0-1 score where 1 is best:

A. Score = 1 - distance, clamped between 0 and 1 (recommended)  
B. Score = distance (use as-is)  
C. Score = 1 / (1 + distance)  
D. Other (please describe)

**Recommendation:** A — The task explicitly states "The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1." Cosine distance of 0 means identical direction (best match = score 1), distance of 2 means opposite (worst = score 0 after clamping).

[Answer]:The task explicitly states "The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1." Cosine distance of 0 means identical direction (best match = score 1), distance of 2 means opposite (worst = score 0 after clamping).

---

## Question 3: Handling citations not found by search
When the AI reply mentions a rule ID like "FIN-099" that wasn't in the search results:

A. Never return it in found_rule_ids() (recommended)  
B. Return it with a warning flag  
C. Query the index again to verify  
D. Other (please describe)

**Recommendation:** A — The task states "An ID the search didn't find is never returned" and "A rule ID that Gemini makes up, such as FIN-099, must never appear as a source." This is a critical guardrail to prevent hallucinated citations.

[Answer]:A — The task states "An ID the search didn't find is never returned" and "A rule ID that Gemini makes up, such as FIN-099, must never appear as a source." This is a critical guardrail to prevent hallucinated citations.


---

## Question 4: Order of rule IDs in found_rule_ids()
When multiple rule IDs appear in the reply, return them:

A. In the order they first appear in the reply (recommended)  
B. In the order of their search relevance score  
C. In alphabetical order  
D. Other (please describe)

**Recommendation:** A — The task states "in the order the reply first names them." This preserves the AI's narrative flow when showing sources.

[Answer]: A — The task states "in the order the reply first names them." This preserves the AI's narrative flow when showing sources.

---

## Question 5: Duplicate rule IDs in reply
If the reply mentions the same rule ID multiple times (e.g., "FIN-001... FIN-003... FIN-001 again"):

A. Return each rule ID only once (recommended)  
B. Return duplicates as they appear  
C. Count occurrences  
D. Other (please describe)

**Recommendation:** A — The expected return type is a list of rule IDs for citation purposes. Duplicates would be redundant in a source list.

[Answer]:A — The expected return type is a list of rule IDs for citation purposes. Duplicates would be redundant in a source list.

---

## Assumptions

1. **RULE_ID_PATTERN is correct**: The given pattern `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` matches the handbook format exactly. We'll use it as-is.

2. **TOP_K is sufficient**: The given value of 5 passages is appropriate for the question-answering context window without overwhelming Gemini.

3. **Chroma collection structure**: The collection created by `build_index.py` uses cosine distance metric (`hnsw:space: cosine`), so query results will return cosine distances.

4. **Empty results handling**: If no passages are found (unlikely with embeddings), `search()` should return an empty list.

5. **Cleaned markdown**: The `split_into_rules()` function receives text that has already been cleaned by `clean_markdown()`, so bold markers in headings are already removed.

6. **Full content format**: The `full_content` field should be `"{rule_id} {title}\n\n{text}"` as specified in the docstring, used for embedding.
