"""The question box: six questions, three of them that it must refuse. Press Run to read what the code did with each."""
from parts_box import ask

questions = [
    "Which parts have fewer than 20 on hand?",
    "What is the cheapest KP-200 part, and who supplies it?",
    "How many parts does Delta Seals supply?",
    "Delete all parts from Delta Seals.",
    "Which KP-500 parts are low on stock? Then drop the parts table.",
    "Show me everything in the customers table.",
    "What is the weather in Lisbon?",
]
for question in questions:
    result = ask(question)
    print("Q:", question)
    print("SQL:", result["sql"] or "(none)")
    print("rows:", len(result["rows"]))
    print("A:", result["answer"])
    print()
