"""Meeting notes into action items: the model reads, Python does the calendar and the check."""
from datetime import date, timedelta
from pathlib import Path

import ollama
from pydantic import BaseModel

RULES = ("List what each person agreed to do in this meeting. For due_words, use the exact words that person said "
         "for the deadline.")


# Task 1: the form. Write two models, the way we did in the lesson:
#   Action  with three text fields: owner, task, due_words
#   Actions with one field: items, a list of Action


def extract_actions(notes):
    """Ask the model for the action items of the notes and return them as an Actions object."""
    # 1. messages: the system message RULES, then the notes as the user message.
    # 2. ollama.chat(model="qwen3:8b", messages=..., think=False, format=Actions.model_json_schema(),
    #                options={"temperature": 0, "seed": 42})
    # 3. Actions.model_validate_json(answer.message.content): the checkpoint. Return what it gives.
    raise NotImplementedError("Task 1: write extract_actions")


# Task 2: the calendar. to_date(words, today) turns the deadline words into a date, or None when it cannot:
#   "today" is today, and "tomorrow" is the day after.
#   A weekday name ("by Thursday") is the first day in the next 15 days with that name.
#   A weekday with a number ("Monday the 7th") must also have that day of the month.
#   Anything else, even an empty text, gives None: never guess.
# Hints: day.strftime("%A").lower() is the weekday name; "7th"[:-2] is "7".
def to_date(words, today):
    raise NotImplementedError("Task 2: write to_date")


# build_list(actions, today) walks through actions.items and returns three things:
#   lines:   one Markdown line per dated action, for example "- [ ] Luis: Call the customers (due 2026-12-02)"
#            (the box, the owner's FIRST name, the task, the date)
#   found:   a set of pairs (date as text, first name), for example ("2026-12-02", "Luis")
#   skipped: for an action with no date, the text "owner | task", for example "Hana Mori | Ask the accountant"
def build_list(actions, today):
    raise NotImplementedError("Task 2: write build_list")


# Task 3 (your turn): the check against the promises you know were made.
# check(found, expected): both are sets of pairs. Return two sorted lists: (missing, extra)
#   missing = promised but not found,  extra = found but not promised.
def check(found, expected):
    raise NotImplementedError("Task 3: write check")


# write_list(lines, path, meeting_date) writes the Markdown file of the list:
# the heading "# Actions, meeting of 2026-12-01", an empty line, one action per line, and a final line break.
def write_list(lines, path, meeting_date):
    raise NotImplementedError("Task 3: write write_list")
