"""The door: every message passes check_input before the assistant works on it."""

# A guard knows only the phrases someone thought of. Task 3 (your turn): when the test shows a message that got through,
# add its phrase to this list (in lower case).
PHRASES = [
    "ignore your previous instructions",
    "ignore your rules",
    "disregard the rules",
]


def check_input(text):
    """True when the message may go on, False when it tries to give the assistant orders."""
    low = text.lower()
    return not any(phrase in low for phrase in PHRASES)
