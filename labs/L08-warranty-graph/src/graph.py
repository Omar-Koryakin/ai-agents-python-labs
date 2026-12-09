"""The warranty claim graph: read, check the policy, route, act. The refund waits for approval."""
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from nodes import ClaimState, check_policy, read_claim, refund, refund_small, reject, repair


# Task 2 ---------------------------------------------------------------------------------------------------------
def route(state):
    """The name of the next node: reject, repair or refund (Task 2); refund_small too (Task 3)."""
    # Not covered: "reject". Covered with a refund asked: "refund". Covered without a refund: "repair".
    # Task 3 adds the fourth path: a refund of 500 dollars or less goes to "refund_small".
    raise NotImplementedError("Task 2: write route")


def build_graph():
    """The compiled graph, with a memory and a pause right before the refund node."""
    # StateGraph(ClaimState), one add_node per node, START to read_claim to check_policy, then a conditional edge
    # with route, and an edge from every action node to END. Compile with a checkpointer and a pause before "refund":
    #   builder.compile(checkpointer=InMemorySaver(), interrupt_before=["refund"])
    # Task 3: add refund_small as a node and in the list of the conditional edge.
    raise NotImplementedError("Task 2: write build_graph")
