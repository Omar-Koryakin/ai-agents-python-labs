"""The service manual assistant: find the chunks, number them in the prompt, ask, and check the numbers cited."""
import re

import ollama

from search import search
from store import load_question_set

MODEL = "qwen3:8b"
MIN_SCORE = 0.5
REFUSAL = "I do not know: nothing in the manuals fits this question."


# Task 1 ---------------------------------------------------------------------------------------------------------
def build_prompt(question, hits):
    """The messages for the model: a system rule, then the numbered excerpts and the question."""
    # A system message: use only the numbered excerpts, write the number of the excerpt after each fact in square
    # brackets like [1], and say "I do not know" when the excerpts do not answer.
    # A user message: "Excerpts:", then one line per hit like  [1] KP-350_service_manual.pdf p. 2: the text,
    # then a blank line and "Question: ..." with the question.
    raise NotImplementedError("Task 1: write build_prompt")


# Task 2 ---------------------------------------------------------------------------------------------------------
def cited_numbers(answer):
    """The source numbers an answer quotes, like [2], in the order they first appear and without repeats."""
    raise NotImplementedError("Task 2: write cited_numbers")


def ask(question, k=3):
    """Search, build the prompt, ask the model. Returns {"answer": text, "sources": the hits that were sent}."""
    raise NotImplementedError("Task 2: write ask (ollama.chat with think=False, temperature 0, seed 42)")


# Task 3 ---------------------------------------------------------------------------------------------------------
def ask_safely(question, k=3):
    """Like ask, but when the best chunk scores below MIN_SCORE the model is not asked at all."""
    raise NotImplementedError("Task 3: write ask_safely")


def grade(question_set):
    """Ask every question of the set with ask_safely and count the right answers (rules in the Task 3 text).
    Returns {"right": number, "total": number, "misses": [the questions answered wrongly]}."""
    raise NotImplementedError("Task 3: write grade")
