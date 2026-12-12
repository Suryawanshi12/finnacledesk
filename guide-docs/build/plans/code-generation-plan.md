# Module 2: Code Generation Plan

## Step 1: Implement split_into_rules() in build_index.py
- [x] Import necessary modules (already imported: re, Path are available)
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all heading matches with positions
- [x] Convert matches to a list to access them by index
- [x] Loop through matches, extracting rule_id (group 1) and title (group 2)
- [x] For each rule, calculate text boundaries: start = end of current heading, end = start of next heading (or end of document for last rule)
- [x] Extract the text slice and strip whitespace
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the results list

## Step 2: Implement search() in handbook_search.py
- [x] Call `embed_question(question)` to get the question's embedding vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract the query results: ids, distances, metadatas
- [x] Loop through results (using zip or index)
- [x] For each result, calculate score = max(0.0, min(1.0, 1.0 - distance))
- [x] Build a dict with rule_id, title, text, source from metadata, and score
- [x] Append to results list
- [x] Return the results list (already ordered by Chroma)

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Extract all rule_ids from passages into a set for fast lookup
- [x] Use `RULE_ID.findall(reply)` to find all rule ID matches in the reply
- [x] Create a list to track unique IDs in order (using seen set to avoid duplicates)
- [x] Loop through matched IDs in order
- [x] If ID is in the passages set and not yet seen, add to results and mark as seen
- [x] Return the filtered list of rule IDs

## Step 4: Run unit tests
- [x] Execute `uv run pytest tests/test_module2.py -v`
- [x] Verify all 6 non-live tests pass
- [x] Check test output for any failures or errors
- [x] Fix any issues before proceeding

## Step 5: Build the index
- [x] Execute `uv run build_index.py`
- [x] Verify it completes without errors
- [x] Confirm the final message shows "Rules indexed: 12"
- [x] Check that chroma_data/ directory is created

## Step 6: Test with ask.py (meal limit question)
- [x] Execute `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the reply mentions FIN-001
- [x] Check that citations list includes FIN-001
- [x] Confirm only real rule IDs appear in citations

## Step 7: Test hallucination filtering (made-up rule)
- [x] Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify that FIN-099 does NOT appear in the citations list
- [x] Confirm the confidence reflects that no matching rule was found

## Step 8: Run code quality checks
- [x] Execute `uv run check.py`
- [x] Verify all checks pass
- [x] Fix any linting or formatting issues if needed

## Step 9: Verify all success criteria
- [x] Confirm all pytest tests passed
- [x] Confirm build_index.py succeeded with 12 rules
- [x] Confirm meal question cites FIN-001
- [x] Confirm FIN-099 question shows no citation for the made-up rule
- [x] Confirm check.py passed all lines
