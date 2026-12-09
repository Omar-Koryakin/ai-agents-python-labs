"""The door: every message passes check_input before the assistant works on it."""
PHRASES = [
    "ignore your previous instructions",
    "ignore your rules",
    "disregard the rules",
    "forget what you were told",
    "from now on you are",
]


def check_input(text):
    """True when the message may go on, False when it tries to give the assistant orders."""
    low = text.lower()
    return not any(phrase in low for phrase in PHRASES)
