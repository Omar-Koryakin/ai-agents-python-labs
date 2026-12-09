"""The support chains of the lab: a reply chain, a claim reader, and a batch run over the claims folder."""
from collections import Counter
from pathlib import Path
from typing import Literal

from pydantic import BaseModel
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from fakes import structured

CLAIMS = Path(__file__).resolve().parent / "data" / "claims"

reply_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are Elena, customer service at Kestrel Pumps. Answer the customer in two or three warm, "
               "clear sentences."),
    ("human", "Customer: {customer}\n\n{email}"),
])


def make_reply_chain(llm):
    """Return the chain reply_prompt | llm | StrOutputParser(): values in, plain text out."""
    return reply_prompt | llm | StrOutputParser()


class ClaimInfo(BaseModel):
    order_number: int | None = None
    model: Literal["KP-200", "KP-350", "KP-500"]
    refund_asked: bool
    urgency: Literal["low", "normal", "high"]


claim_prompt = ChatPromptTemplate.from_messages([
    ("system", "Read the warranty claim. Give the order number if there is one, the pump model, whether the "
               "customer asks for a refund, and the urgency."),
    ("human", "{claim}"),
])


def make_claim_chain(llm):
    """Return a chain that reads one claim text (gap {claim}) and returns a ClaimInfo object."""
    return claim_prompt | structured(llm, ClaimInfo)


def triage_claims(chain, folder=CLAIMS):
    """Run the chain over every .txt file of the folder (sorted by name) with ONE batch call, two at a time."""
    texts = [{"claim": f.read_text(encoding="utf-8")} for f in sorted(Path(folder).glob("*.txt"))]
    return chain.batch(texts, config={"max_concurrency": 2})


def count_by(results, field):
    """Count the results by one field, for example count_by(results, "urgency") gives {"normal": 2, "high": 3}."""
    return dict(Counter(getattr(r, field) for r in results))


def urgent_orders(results):
    """The order numbers of the claims with urgency high, as a sorted list (leave out claims without an order number)."""
    return sorted(r.order_number for r in results if r.urgency == "high" and r.order_number is not None)
