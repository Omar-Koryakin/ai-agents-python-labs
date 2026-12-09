"""The router: sorts a question into manual, desk, greeting or other. The first rule with a word in the question wins.
Task 3: when the test shows a question sent to the wrong route, look here: which word of the question is missing?"""
import re

RULES = [
    ("greeting", {"hello", "hi", "thanks", "thank", "goodbye"}),
    ("desk", {"order", "orders", "stock", "ship", "price", "cost", "ticket", "tickets"}),
    ("manual", {"manual", "check", "repair", "fix", "set", "often", "clean", "cleaned", "troubleshoot"}),
]


def route(question):
    asked = set(re.findall(r"[a-z]+", question.lower()))
    for kind, keywords in RULES:
        if asked & keywords:
            return kind
    return "other"
