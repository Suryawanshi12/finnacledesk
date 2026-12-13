"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Pattern to find staff IDs: E or e followed by exactly three digits
STAFF_ID_PATTERN = re.compile(r'[Ee]\d{3}')


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff ID matches in the text
    matches = STAFF_ID_PATTERN.findall(text)
    
    if not matches:
        return None
    
    # Check if any match is a different employee's ID (case-insensitive comparison)
    asker_upper = asker_id.upper()
    for match in matches:
        if match.upper() != asker_upper:
            return {
                "title": "Access denied",
                "reason": "You can only view your own expense claims and information."
            }
    
    return None
