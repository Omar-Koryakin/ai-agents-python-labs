"""The support chains of the lab: a reply chain, a claim reader, and a batch run over the claims folder."""
from collections import Counter
from pathlib import Path
from typing import Literal

from pydantic import BaseModel
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from fakes import structured

CLAIMS = Path(__file__).resolve().parent / "data" / "claims"

# Task 1: the reply chain --------------------------------------------------------------------------------------------
# reply_prompt: ChatPromptTemplate.from_messages with a system message and a human message.
#   The system message says who writes: Elena, customer service at Kestrel Pumps, in two or three warm sentences.
#   The human message has two gaps: {customer} and {email}.
reply_prompt = None


def make_reply_chain(llm):
    """Return the chain reply_prompt | llm | StrOutputParser(): values in, plain text out."""
    raise NotImplementedError("Task 1: join the template, the model and the parser with the pipe sign")


# Task 2: the claim reader --------------------------------------------------------------------------------------------
class ClaimInfo(BaseModel):
    # Fields: order_number (a whole number, or empty when the claim has none), model (only KP-200, KP-350 or KP-500),
    # refund_asked (True or False), urgency (only low, normal or high).
    pass


def make_claim_chain(llm):
    """Return a chain that reads one claim text (gap {claim}) and returns a ClaimInfo object."""
    raise NotImplementedError("Task 2: a template with one gap, then structured(llm, ClaimInfo), and no parser after it")


# Task 3: the whole folder --------------------------------------------------------------------------------------------
def triage_claims(chain, folder=CLAIMS):
    """Run the chain over every .txt file of the folder (sorted by name) with ONE batch call, two at a time."""
    raise NotImplementedError("Task 3")


def count_by(results, field):
    """Count the results by one field, for example count_by(results, "urgency") gives {"normal": 2, "high": 3}."""
    raise NotImplementedError("Task 3")


def urgent_orders(results):
    """The order numbers of the claims with urgency high, as a sorted list (leave out claims without an order number)."""
    raise NotImplementedError("Task 3")
