# Module 2: RAG over the Handbook - Requirements

## Goal

Enable FinnacleDesk to answer Finance policy questions using the company handbook as the source, instead of Gemini's training memory. The desk must find relevant handbook rules, pass them to Gemini as context, and show only verified rule IDs as sources so the finance team can audit every answer.

## Functional Requirements

### FR1: Split handbook into searchable passages
The handbook must be split into 12 individual rules, each identified by its rule ID (e.g., FIN-001, AUTO-001). Each rule is one passage with:
- `rule_id`: the identifier (e.g., "FIN-001")
- `title`: the rule name (e.g., "Meals")
- `text`: the rule's content, running from the end of its heading to the start of the next heading
- `full_content`: the text that gets embedded, formatted as `"{rule_id} {title}\n\n{text}"`

**Test:** `split_into_rules()` returns exactly 12 rules from the saved handbook, each with all four fields. FIN-001's text contains "2,500" (the meal limit) but not "FIN-003" (the next rule's ID).

### FR2: Find the most relevant passages
Given a question, search the indexed handbook using semantic similarity (embeddings and cosine distance) and return the TOP_K (5) closest passages, ordered best match first. Each passage includes its metadata and a similarity score from 0 (unrelated) to 1 (highly relevant).

**Test:** With a fake embedder that points questions at FIN-003, `search()` returns FIN-003 as the first passage with score > 0.99. All scores are between 0 and 1, and passages are ordered best-first.

### FR3: Filter citations to verified rule IDs only
Extract rule IDs that the AI reply mentions, keeping only those that actually appeared in the search results. Return them in the order the reply first names them, with no duplicates. A hallucinated rule ID such as FIN-099 must never appear in the citations list.

**Test:** If the reply says "FIN-099 and FIN-001" but the search found only FIN-001 and FIN-003, `found_rule_ids()` returns `["FIN-001"]`. The made-up FIN-099 is filtered out.

## Guardrails

**G1: No hallucinated sources**  
The desk must never show a rule ID that the search didn't find. This is critical for auditability: finance staff must be able to verify every citation.  
**How enforced:** `found_rule_ids()` checks each mentioned rule ID against the `passages` list before including it. Only IDs present in `passages` are returned.

**G2: No cross-contamination between rules**  
When splitting the handbook, each rule's text must contain only its own content, not the next rule's heading or text.  
**How enforced:** `split_into_rules()` uses regex to find heading positions, then slices text from one heading's end to the next heading's start. The handbook format (one heading per rule) makes boundaries unambiguous.

**G3: Preserve search ranking**  
More relevant passages must rank higher than less relevant ones, so Gemini sees the best matches first.  
**How enforced:** `search()` uses Chroma's query results as-is (Chroma ranks by distance), converting distance to score with `1 - distance` to make higher scores mean better matches.

## Success Criteria

1. `uv run pytest tests/test_module2.py` passes all tests (live test skipped without RUN_LIVE=1)
2. `uv run build_index.py` ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 in its sources
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for the made-up FIN-099
5. `uv run check.py` passes every line (code quality checks)

## Out of Scope

- Modifying the embedding model or download logic (given and working)
- Changing handler.py, main.py, or the UI (given and working)
- Adding conversation history to searches (Module 2 is single-turn only)
- Customizing TOP_K or search parameters (uses given constants)
