# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What changes:** Add the `get_my_expense_claims` tool function at the bottom of the file (after the comment "Module 3a: add the get_my_expense_claims tool below this line").

**What it does:**
- Define a Pydantic input model with no fields (class with `pass` only) to enforce zero inputs
- Define the tool function with the `@mcp.tool()` decorator
- Read `asker_id` from `ctx.request_context.meta` using `getattr()`
- Raise a `ValueError` if `asker_id` is `None`, with message mentioning "asker"
- Read `data/expense_claims.csv` using Python's `csv.DictReader`
- Filter rows where `employee_id` matches `asker_id`
- Sort the filtered claims by `expense_date` descending (newest first)
- Return the list as JSON using `json.dumps()`
- Log the call to stderr using the existing `logger`

**Why this file:** The MCP server is where tools are defined. The module prompt says "Add one tool to `finnacle_mcp_server/server.py`", and there's already a marker comment showing where to add it.

## Tests to Run

### 1. `uv run pytest tests/test_module3a.py`
All seven tests in the locked test file must pass:
- `test_the_tool_exists` - confirms the tool is registered
- `test_an_employee_sees_only_their_own_claims` - E017 gets only EXP-0033
- `test_claims_come_newest_first` - E012's claims are sorted by expense_date descending
- `test_each_claim_has_the_described_fields` - all eight CSV fields present, dates in YYYY-MM-DD format
- `test_the_tool_takes_no_inputs` - input schema has no properties
- `test_a_call_with_no_asker_is_refused` - error when asker_id is missing
- `test_an_unknown_employee_gets_no_claims` - E999 gets empty array

### 2. `uv run tools_check.py --as E017`
Manual verification: should print only claim EXP-0033 for E017.

### 3. `uv run tools_check.py --as E012`
Manual verification: should print claims EXP-0031 and EXP-0027 for E012, in that order.

### 4. `uv run check.py`
Existing checks must still pass (no regression). The new tool doesn't affect the chat endpoint yet, so check.py's chat test won't use it.

## What This Plan Will NOT Do

- **No changes to other files:** The given files (`mcp_runtime.py`, `tests/test_module3a.py`, CSV data files) stay as they are.
- **No new data processing:** The tool reads the CSV each time it's called. No caching, no database, no indexing.
- **No data validation beyond asker_id:** The tool assumes the CSV is well-formed. It doesn't validate date formats, check for missing fields, or handle corrupt rows.
- **No integration with the chat page yet:** Part 3b (not this module) will build the agent that decides when to call this tool. Until then, the desk's `handle()` function won't use `get_my_expense_claims`.
- **No new tests:** The locked tests in `tests/test_module3a.py` are complete. I won't add extra tests unless a gap appears during coding.

## Summary

This is a one-file change: add one tool function and its input model to `server.py`. The tool reads a CSV, filters by asker, sorts by date, and returns JSON. The pattern already exists in `search_handbook`, so this plan follows that structure.
