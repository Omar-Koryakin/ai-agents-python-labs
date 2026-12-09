"""Samuel's questions, answered from the manuals by meaning. Press Run with this file open."""
from search import best_per_manual, format_hit, search

questions = [
    "How long does Kestrel Pumps take to answer a warranty claim?",
    "What is the part number of the KP-350 shaft seal set?",
    "How often do I clean the KP-200 foot valve strainer?",
]
for question in questions:
    print("Q:", question)
    for hit in search(question, k=3):
        print("  ", format_hit(hit), "-", hit["text"][:70])
    print()

print("Which manual has the best seal part number?")
for hit in best_per_manual("What is the part number of the seal?"):
    print("  ", format_hit(hit))
print("Only in the KP-200 manual:")
for hit in search("What is the part number of the seal?", k=1, where={"doc": "KP-200_service_manual.pdf"}):
    print("  ", format_hit(hit))
