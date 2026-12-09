"""Five questions about the tickets spreadsheet. Press Run: the agent picks the tools, and the check lists the
numbers in each answer that no tool produced."""
from agent import ask
from check import unverified

questions = [
    'How many tickets have the status "open"?',
    'How many tickets have the status "closed"?',
    "How many hours did the tickets of the KP-350 take?",
    "Which 3 issues come up most often?",
    "How many hours did all tickets take in total?",
]
for question in questions:
    answer, results = ask(question)
    print("Q:", question)
    print("A:", answer)
    print("unverified numbers:", unverified(answer, results))
    print()
