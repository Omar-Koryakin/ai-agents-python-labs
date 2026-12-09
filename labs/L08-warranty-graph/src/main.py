"""Hana's morning: the five claims of the claims folder run through the graph. Press Run with this file open."""
from pathlib import Path

from graph import build_graph

CLAIMS = Path(__file__).resolve().parent / "data" / "claims"
graph = build_graph()

for number, path in enumerate(sorted(CLAIMS.glob("*.txt")), 1):
    config = {"configurable": {"thread_id": f"claim-{number}"}}
    graph.invoke({"text": path.read_text(encoding="utf-8"), "log": []}, config)
    if graph.get_state(config).next == ("refund",):
        print(f"[{path.name}] paused before the refund: waiting for the operations manager")
        graph.invoke(None, config)          # in real work this line waits for a yes; here we approve to see the rest
    state = graph.get_state(config).values
    print(f"[{path.name}] {state['decision']}: {state['reply']}")
    print("   steps:", " > ".join(state["log"]))
