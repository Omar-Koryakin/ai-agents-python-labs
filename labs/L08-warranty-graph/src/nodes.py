"""The nodes of the warranty claim agent. Every node takes the state and returns only the fields it changes."""
import re
from operator import add
from typing import Annotated, TypedDict


class ClaimState(TypedDict, total=False):
    text: str                      # the claim as the customer wrote it
    order_number: int
    model: str
    refund_amount: int             # dollars the customer asks back, 0 when no refund is asked
    decision: str                  # "covered" or "not_covered"
    reason: str
    reply: str                     # the letter to the customer
    refund_paid: bool
    log: Annotated[list[str], add]  # grows: every node adds a line, none replaces the list


# Section 2 of the warranty policy, as words to look for in a claim and the name of the exclusion.
EXCLUSIONS = [
    (("dry running", "ran dry", "without water"), "dry running"),
    (("one phase", "phase was missing", "no overload relay"), "a missing phase without motor protection"),
    (("frost", "cold", "freez"), "frost damage"),
]


# Task 1 ---------------------------------------------------------------------------------------------------------
def read_claim(state):
    """Read the order number, the pump model and the refund amount out of the claim text."""
    # re.search finds "Order 10731", "KP-350" and "refund of 1,890" in state["text"].
    # Return a dictionary with order_number (int), model, refund_amount (int, 0 when no refund is asked) and a
    # log with one line, for example {"log": ["read claim: order 10731"]}. Return only the fields this node changes.
    raise NotImplementedError("Task 1: write read_claim")


def check_policy(state):
    """Compare the claim with the exclusions of the policy: decision covered or not_covered, and the reason."""
    # Look in the lower-case text for the words of every entry of EXCLUSIONS. Return decision, reason and a log line.
    # The reason of a refused claim names the exclusion, for example "Not covered: frost damage (policy section 2)."
    raise NotImplementedError("Task 1: write check_policy")


def reject(state):
    """Write the letter for a claim the policy does not cover."""
    return {"reply": f"Order {state['order_number']}: we are sorry, we cannot accept this claim. {state['reason']}",
            "log": ["claim rejected"]}


def repair(state):
    """Write the letter for a covered claim without a refund."""
    return {"reply": f"Order {state['order_number']}: your claim is accepted and we arrange the repair of your "
                     f"{state['model']}.", "log": ["repair arranged"]}


def refund(state):
    """The refund above 500 dollars: it only runs after the operations manager approved it."""
    return {"refund_paid": True,
            "reply": f"Order {state['order_number']}: your refund of {state['refund_amount']} dollars is approved "
                     "and will be paid within 14 days.", "log": ["refund paid after approval"]}


# Task 3 ---------------------------------------------------------------------------------------------------------
def refund_small(state):
    """A refund of 500 dollars or less: no approval needed. Set refund_paid, write the reply, add a log line."""
    raise NotImplementedError("Task 3: write refund_small")
