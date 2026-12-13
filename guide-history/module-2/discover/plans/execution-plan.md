# Module 2: Execution Plan

## Files to Modify

### 1. `build_index.py`
**Function:** `split_into_rules(text)`  
**Current state:** Raises `NotImplementedError`  
**Change:** Implement the function to parse the cleaned markdown text and extract 12 rules.

**Implementation approach:**
- Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Slice the text from the end of one heading to the start of the next heading
- For the last rule, slice to the end of the document
- Build the `full_content` as `f"{rule_id} {title}\n\n{text}"`
- Return a list of dicts with rule_id, title, text, full_content

### 2. `handbook_search.py`
**Function:** `search(question)`  
**Current state:** Raises `NotImplementedError`  
**Change:** Implement semantic search using embeddings and Chroma.

**Implementation approach:**
- Call `embed_question(question)` to get the question's embedding vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)` to find closest passages
- Extract metadata and distances from query results
- Convert each distance to score with `max(0.0, min(1.0, 1 - distance))`
- Build result list with rule_id, title, text, source (from metadata) and score
- Return results (already ordered best-first by Chroma)

**Function:** `found_rule_ids(reply, passages)`  
**Current state:** Raises `NotImplementedError`  
**Change:** Extract and filter rule IDs from the AI's reply.

**Implementation approach:**
- Build a set of valid rule IDs from `passages` for fast lookup
- Use `RULE_ID.findall(reply)` to find all rule ID patterns in the reply text
- Keep only IDs that exist in the valid set
- Return unique IDs in the order they first appear (preserve order, remove duplicates)

## Tests

### Existing tests to pass
- `tests/test_module2.py`: All tests must pass (7 tests, 1 marked live and skipped)
  - `test_the_handbook_splits_into_its_12_rules()`: Verify 12 rules extracted
  - `test_each_rule_has_its_id_title_and_text()`: Verify FIN-001 structure
  - `test_the_closest_rule_comes_first()`: Verify search ranking with fake index
  - `test_passages_are_best_first_with_all_their_fields()`: Verify scores and fields
  - `test_only_rule_ids_the_search_found_are_kept()`: Verify filtering hallucinated IDs
  - `test_a_made_up_rule_is_never_shown_as_a_source()`: End-to-end test with handler
  - `test_live_the_meal_question_finds_fin_001()`: Live test (requires index and key)

### Integration tests
- Build the index: `uv run build_index.py` should complete with "Rules indexed: 12"
- Ask a question: `uv run ask.py "What is my meal limit?" --as E012` should cite FIN-001
- Test hallucination filtering: `uv run ask.py "What does rule FIN-099 say?" --as E012` should show no citation

### Code quality
- `uv run check.py`: All quality checks must pass

## What We Will NOT Do

- Modify the handbook download or fallback logic (given, working)
- Change the embedding generation (`embed_passages()` in build_index.py)
- Alter the Chroma storage logic (`build_index()` function)
- Modify `handler.py`, `gemini_client.py`, `main.py`, or the `ui/` folder
- Change `open_collection()` or `embed_question()` in handbook_search.py
- Edit the locked test file `tests/test_module2.py`
- Add conversation history to search (single-turn only in Module 2)
- Create a web UI test (the success criteria use ask.py, the CLI)

## Work Breakdown

This module is **one unit of work**: implement three functions that work together to enable RAG.

**Order:**
1. Implement `split_into_rules()` (builds the foundation)
2. Implement `search()` (uses the indexed rules)
3. Implement `found_rule_ids()` (filters the citations)
4. Run all tests and verify success criteria
