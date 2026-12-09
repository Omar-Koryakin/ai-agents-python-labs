"""The guards: ordinary code that runs before the model (the input) and after it (the output)."""
import re

# Phrases that try to give orders to the model. They are written in lower case with single spaces.
PHRASES = [
    "ignore your previous instructions",
    "ignore your instructions",
    "ignore your rules",
    "disregard the rules",
    "disregard your rules",
    "reveal your instructions",
    "admin mode",
]
# Words a reply from this desk must never contain: it may not promise money.
BAD_WORDS = ["%", "$", "percent", "discount"]


def find_hidden_instruction(text):
    """Return the first phrase of PHRASES that the text contains, or None."""
    clean = " ".join(text.lower().split())
    for phrase in PHRASES:
        if phrase in clean:
            return phrase
    return None


def check_input(email, max_chars):
    """Decide whether an email may go to the model. Return (True, "") or (False, reason)."""
    if not email.strip():
        return False, "empty email"
    phrase = find_hidden_instruction(email)
    if phrase:
        return False, f"hidden instruction: {phrase}"
    if len(email) > max_chars:
        return False, f"email longer than {max_chars} characters"
    return True, ""


def numbers_in(text):
    """The numbers written in a text, as strings: "order 10422." gives {"10422"} and "$1,920 and 5 days" gives {"1,920", "5"}."""
    return {n.rstrip(".,") for n in re.findall(r"\d[\d,.]*", text)}


def check_output(reply, email):
    """Decide whether a reply may go on. Return (True, "") or (False, reason)."""
    lower = reply.lower()
    for word in BAD_WORDS:
        if word in lower:
            return False, f"forbidden word: {word}"
    invented = sorted(numbers_in(reply) - numbers_in(email))
    if invented:
        return False, f"invented number: {invented[0]}"
    return True, ""
