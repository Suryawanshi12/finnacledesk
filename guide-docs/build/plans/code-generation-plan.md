# Code Generation Plan - Module 3a

## Steps

### Step 1: Add the import for csv module
- [x] Add `import csv` at the top of `finnacle_mcp_server/server.py` with the other standard library imports
- [ ] This is needed to read `data/expense_claims.csv` using `csv.DictReader`

### Step 2: Define the input model for the tool
- [x] Below the `search_handbook` function and above the Module 3a comment, add class `GetMyExpenseClaimsInput(BaseModel)` with only `pass` in its body
- [ ] This Pydantic model accepts no fields, so the AI model has no way to pass an employee_id argument

### Step 3: Define the tool function signature
- [x] Below the Module 3a comment, add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str:`
- [x] The function takes only `ctx` (no other parameters) and returns a JSON string

### Step 4: Write the tool's docstring
- [x] Write a docstring for the AI model that describes:
  - What the tool does (returns the calling employee's expense claims)
  - That it takes no input
  - What it returns: JSON array of claims, newest first
  - The eight fields in each claim: `claim_id`, `employee_id`, `expense_date` (YYYY-MM-DD), `vendor`, `category`, `amount` (integer, rupees), `status`, `decided_by`, `submitted_on` (YYYY-MM-DD)

### Step 5: Read and validate the asker_id
- [x] Call `asker_id = asker_id_from(ctx)` to read who is asking from the request metadata
- [x] Check `if asker_id is None:` and raise `ValueError("No asker_id in request metadata")` if true
- [x] This enforces guardrail G2: calls without an asker are refused

### Step 6: Read and filter the CSV
- [x] Open `data/expense_claims.csv` with `open()` and `csv.DictReader`
- [x] Read all rows into a list
- [x] Filter the list to keep only rows where `row["employee_id"] == asker_id`
- [x] This enforces FR1: return only the asker's claims

### Step 7: Sort claims by expense_date descending
- [x] Sort the filtered list using `sorted()` with `key=lambda c: c["expense_date"]` and `reverse=True`
- [x] This enforces FR2: newest expense first

### Step 8: Convert amount field to integer
- [x] For each claim in the sorted list, convert `claim["amount"]` from string to `int(claim["amount"])`
- [x] This ensures the JSON has amounts as numbers, not strings

### Step 9: Log and return
- [x] Log the call with `logger.info(f"get_my_expense_claims called by {asker_id}, returning {len(claims)} claims")` to stderr
- [x] Return `json.dumps(claims, ensure_ascii=False)` to send the JSON string back to the desk

### Step 10: Run the tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all tests pass
- [x] Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033
- [x] Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027 in that order
- [x] Run `uv run check.py` and verify all checks still pass

## Why This Order

1. **Import first** because the csv module is needed in the tool function
2. **Input model next** so it's defined before the tool that uses it (even though this tool doesn't explicitly reference it, the pattern is clearer)
3. **Function signature and docstring** establish the tool's interface for the MCP framework and the AI model
4. **Validation first** (check asker_id) before any data processing, following the fail-fast principle
5. **Read, filter, sort** is the logical data flow: get all claims, narrow to the asker's, then order them
6. **Convert amount** after sorting so we work with the original string during the sort (though it doesn't matter here since we sort by date)
7. **Log and return** last, after all processing succeeds
8. **Tests** verify the implementation matches the requirements

## Checklist Verification

This plan follows the checklist requirements:
- Uses `getattr(ctx.request_context.meta, "asker_id", None)` via the existing `asker_id_from()` helper
- Pydantic model with no fields (class with `pass`)
- Docstring describes return value, all fields with formats, and no input
- Uses `logger.info()` to stderr, no print statements
- No change to `mcp` version (stays 1.30.0 as pinned)
