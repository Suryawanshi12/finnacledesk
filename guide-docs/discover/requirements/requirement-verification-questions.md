# Requirements Verification Questions - Module 3a

## Question 1: Empty result handling
When an employee has no expense claims yet (like E999 in the test), what should the tool return?

**Options:**
- A. An empty JSON array `[]` **(Recommended)**
- B. A JSON object with a message like `{"claims": [], "message": "No claims found"}`
- C. An error stating "No claims found for this employee"
- D. Other (please describe)

**Why A is recommended:** The test `test_an_unknown_employee_gets_no_claims()` expects an empty list. An empty array is the natural representation of "zero claims" and lets the AI model compose its own message.

[Answer]:A

---

## Question 2: Error message specificity
When a call arrives with no asker_id in the metadata (a system error, not a normal case), how specific should the error message be?

**Options:**
- A. Generic: "Invalid request" 
- B. Specific: "No asker_id in request metadata" **(Recommended)**
- C. User-friendly: "Unable to identify the requesting employee"
- D. Other (please describe)

**Why B is recommended:** The test checks that "asker" appears in the error message. Since this is a system-level error (the desk forgot to pass who is asking), a technical message helps with debugging.

[Answer]:B

---

## Question 3: Date field format in CSV
The expense_claims.csv has dates in YYYY-MM-DD format already. Should the tool validate and reformat these dates, or return them as-is from the CSV?

**Options:**
- A. Return as-is from CSV, assuming the data file is correct **(Recommended)**
- B. Parse and reformat to ensure YYYY-MM-DD format
- C. Validate the format and raise an error if incorrect
- D. Other (please describe)

**Why A is recommended:** The CSV is a given file with correct data. Parsing and reformatting adds complexity with no benefit. If the CSV changes format later, that's a data quality issue to fix at the source.

[Answer]: A

---

## Question 4: Amount field handling
The CSV stores amounts as integers (e.g., 650, 4200). Should the tool return these as numbers or format them differently?

**Options:**
- A. Return as numbers (integers) from the CSV **(Recommended)**
- B. Return as formatted strings with commas (e.g., "4,200")
- C. Return as floating-point numbers with decimals (e.g., 4200.00)
- D. Other (please describe)

**Why A is recommended:** The description will state "amounts in rupees" so the AI model knows the unit. Returning raw numbers lets the model format them in its reply if needed. The test expects `claim["amount"]` to work directly as a number.

[Answer]:A

---

## Question 5: Sorting by newest first
The CSV has both `expense_date` (when the expense occurred) and `submitted_on` (when the claim was filed). Which date should determine "newest first"?

**Options:**
- A. Sort by `expense_date` descending **(Recommended)**
- B. Sort by `submitted_on` descending
- C. Sort by `claim_id` descending (assuming higher IDs are newer)
- D. Other (please describe)

**Why A is recommended:** From an employee's perspective, "newest claims" likely means "most recent expenses." The expense_date is what they'll remember. The test checks that E012's claims come back as EXP-0031 then EXP-0027, and EXP-0031 has expense_date 2026-12-02 while EXP-0027 has 2026-11-20, confirming expense_date is the sort key.

[Answer]:A. Sort by `expense_date` descending **(Recommended)**

---

## Assumptions

Based on the given files and tests, I'm assuming:

1. **CSV structure is stable:** The columns in `data/expense_claims.csv` won't change during development. The tool will read all columns and return them as-is.

2. **No CSV errors:** The CSV file is well-formed (no missing fields, no corrupt rows). The tool doesn't need error handling for malformed CSV data.

3. **Employee IDs are case-sensitive:** "E017" and "e017" are different. The tool will do an exact match on the employee_id column.

4. **All CSV fields are returned:** The tool returns every column from the CSV (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on) as a dictionary per claim, with no filtering or transformation.

5. **The tool runs synchronously:** Reading a small CSV file is fast enough that the tool doesn't need async I/O or caching.

6. **The data/ folder is in the working directory:** The MCP server's `cwd` is set to the project root by `mcp_runtime.py`, so the tool can open `data/expense_claims.csv` with a relative path.

Please fill in your answers above, and let me know if any assumption is incorrect.
