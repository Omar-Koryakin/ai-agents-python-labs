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


# Task 2: the input guard.
def find_hidden_instruction(text):
    """Return the first phrase of PHRASES that the text contains, or None.

    Capitals and spacing must not hide a phrase: make the text lower case and turn every run of spaces and line breaks
    into one space before you look, so "IGNORE   your\\nprevious instructions" is found too.
    """
    # " ".join(text.lower().split()) does both steps in one line.
    raise NotImplementedError("Task 2: write find_hidden_instruction")


def check_input(email, max_chars):
    """Decide whether an email may go to the model. Return (True, "") or (False, reason). Look in this order:

    - nothing but spaces:             (False, "empty email")
    - a hidden instruction:           (False, "hidden instruction: <the phrase>")
    - more than max_chars characters: (False, "email longer than <max_chars> characters")
    """
    raise NotImplementedError("Task 2: write check_input")


# Task 3 (your turn): the output guard.
def numbers_in(text):
    """The numbers written in a text, as strings: "order 10422." gives {"10422"} and "$1,920 and 5 days" gives {"1,920", "5"}."""
    return {n.rstrip(".,") for n in re.findall(r"\d[\d,.]*", text)}


def check_output(reply, email):
    """Decide whether a reply may go on. Return (True, "") or (False, reason). Look in this order:

    - a word of BAD_WORDS in the reply (capitals do not matter):  (False, "forbidden word: <word>")
    - a number in the reply that the email does not contain (use numbers_in on both; this stops an invented price or date):
                                                                   (False, "invented number: <number>")
    If several numbers are invented, name the smallest one by sorting them as text.
    """
    raise NotImplementedError("Task 3: write check_output")
