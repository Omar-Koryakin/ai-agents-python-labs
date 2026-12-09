"""The warranty claim graph: read, check the policy, route, act. The refund waits for approval."""
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from nodes import ClaimState, check_policy, read_claim, refund, refund_small, reject, repair


def route(state):
    """The name of the next node: reject, repair, refund (above 500 dollars) or refund_small (500 or less)."""
    if state["decision"] == "not_covered":
        return "reject"
    amount = state.get("refund_amount", 0)
    if amount > 500:
        return "refund"
    if amount > 0:
        return "refund_small"
    return "repair"


def build_graph():
    """The compiled graph, with a memory and a pause right before the refund node."""
    builder = StateGraph(ClaimState)
    builder.add_node("read_claim", read_claim)
    builder.add_node("check_policy", check_policy)
    builder.add_node("reject", reject)
    builder.add_node("repair", repair)
    builder.add_node("refund", refund)
    builder.add_node("refund_small", refund_small)
    builder.add_edge(START, "read_claim")
    builder.add_edge("read_claim", "check_policy")
    builder.add_conditional_edges("check_policy", route, ["reject", "repair", "refund", "refund_small"])
    for name in ("reject", "repair", "refund", "refund_small"):
        builder.add_edge(name, END)
    return builder.compile(checkpointer=InMemorySaver(), interrupt_before=["refund"])
