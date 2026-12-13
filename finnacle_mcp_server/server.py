"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


class GetMyExpenseClaimsInput(BaseModel):
    """Input model for get_my_expense_claims: no fields, so the model cannot name an employee."""
    pass


# Module 3a: add the get_my_expense_claims tool below this line.

@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the calling employee's expense claims.

    This tool takes no input. It returns the expense claims of the employee who is asking,
    sorted by expense date (newest first), as a JSON array.

    Returns: JSON array of expense claim objects. Each claim has these fields:
    - claim_id: string, the claim's unique ID (e.g. "EXP-0033")
    - employee_id: string, the employee who made the claim (e.g. "E017")
    - expense_date: string in YYYY-MM-DD format, when the expense occurred
    - vendor: string, where the expense was made
    - category: string, type of expense (e.g. "meal", "local_conveyance")
    - amount: integer, expense amount in rupees
    - status: string, claim status (e.g. "approved", "pending")
    - decided_by: string, who approved/rejected the claim (empty if pending)
    - submitted_on: string in YYYY-MM-DD format, when the claim was submitted
    """
    # Read who is asking from the request metadata (set by the desk, never by the AI model)
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("No asker_id in request metadata")

    # Read all expense claims from CSV
    with open("data/expense_claims.csv", "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)

    # Filter to only the asker's claims
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]

    # Sort by expense_date descending (newest first)
    my_claims.sort(key=lambda c: c["expense_date"], reverse=True)

    # Convert amount from string to integer
    for claim in my_claims:
        claim["amount"] = int(claim["amount"])

    logger.info("get_my_expense_claims called by %s, returning %d claims", asker_id, len(my_claims))
    return json.dumps(my_claims, ensure_ascii=False)

