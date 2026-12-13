# Requirements - Module 3a: Employee Expense Claims Tool

## Goal

Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims, sorted by expense date (newest first), as JSON. This tool gives the AI model access to private employee data while enforcing that an employee can only see their own claims.

## Functional Requirements

### FR1: Return only the asker's claims
The tool reads who is asking from `ctx.request_context.meta.asker_id` and filters `data/expense_claims.csv` to return only rows where `employee_id` matches the asker. Claims are returned as a JSON array of dictionaries, one per claim, with all CSV columns: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

**Test:** `test_an_employee_sees_only_their_own_claims()` calls the tool as E017 and verifies the result contains only claim EXP-0033 (which belongs to E017).

### FR2: Sort by newest expense date first
Claims are sorted by the `expense_date` field in descending order, so the most recent expense appears first in the array.

**Test:** `test_claims_come_newest_first()` calls the tool as E012 and verifies the claims come back as EXP-0031 (expense_date 2026-12-02) before EXP-0027 (expense_date 2026-11-20).

### FR3: Return all described fields in correct format
Each claim dictionary has eight fields. Dates (`expense_date`, `submitted_on`) are strings in YYYY-MM-DD format. `amount` is an integer (rupees). Other fields are strings.

**Test:** `test_each_claim_has_the_described_fields()` checks that a claim has all eight fields and that `expense_date` is in YYYY-MM-DD format (e.g., "2026-12-07").

### FR4: Accept no inputs from the model
The tool's input schema has no fields. A Pydantic model with no properties enforces this, so the AI model has no way to specify an employee ID in the tool's arguments.

**Test:** `test_the_tool_takes_no_inputs()` reads the tool's `inputSchema` and confirms it has no properties.

### FR5: Handle employees with no claims
If the asker has no claims in the CSV (or is not in the CSV at all), the tool returns an empty JSON array `[]`.

**Test:** `test_an_unknown_employee_gets_no_claims()` calls the tool as E999 (not in the CSV) and expects an empty list.

## Guardrails

### G1: The model cannot name an employee
The tool accepts zero inputs. The asker's identity comes from the system (the desk, via `mcp_runtime.py`), never from the AI model. This prevents prompt injection attacks where a user asks "show me Alice's claims" and the model tries to pass `employee_id: "Alice"`.

**How code enforces it:** A Pydantic input model with no fields. The MCP framework validates the input against this schema before the tool function runs.

**Test:** `test_the_tool_takes_no_inputs()` confirms the schema has no properties.

### G2: Calls without an asker are refused
If `ctx.request_context.meta.asker_id` is missing (a system error, meaning the desk forgot to pass who is asking), the tool raises an error immediately. It never returns claims.

**How code enforces it:** The tool calls `getattr(ctx.request_context.meta, "asker_id", None)` and checks if the result is `None`. If so, it raises a `ValueError` with a message that includes the word "asker."

**Test:** `test_a_call_with_no_asker_is_refused()` calls the tool without passing `meta`, and confirms the result has `isError=True` and the error message mentions "asker."

### G3: No data leaks to standard output
The MCP server communicates over standard output (stdio). Any print statement breaks the protocol. All logging goes to standard error using Python's `logging` module.

**How code enforces it:** The tool uses `logger.info()` or `logger.error()` for any diagnostic messages. No `print()` calls.

**Test:** Implicit in all tests—if the tool printed to stdout, the MCP session would fail and the tests would error out rather than pass.

## Summary

This tool is the desk's first access to private employee data. The design ensures an employee sees only their own claims, with the asker's identity controlled by the system, not the AI model. The tool returns claims in a format the model can cite (newest first, dates as YYYY-MM-DD, amounts in rupees), with clear field names matching the CSV structure.
