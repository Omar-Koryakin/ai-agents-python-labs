"""The router: sorts a question into manual, desk, greeting or other. The first rule with a word in the question wins."""
import re

RULES = [
    ("greeting", {"hello", "hi", "thanks", "thank", "goodbye"}),
    ("desk", {"order", "orders", "stock", "ship", "price", "cost", "ticket", "tickets"}),
    ("manual", {"manual", "check", "repair", "fix", "set", "often", "clean", "cleaned", "troubleshoot", "warranty", "hours", "backwards"}),
]


def route(question):
    asked = set(re.findall(r"[a-z]+", question.lower()))
    for kind, keywords in RULES:
        if asked & keywords:
            return kind
    return "other"
