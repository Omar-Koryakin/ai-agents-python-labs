"""Meeting notes into action items: the model reads, Python does the calendar and the check."""
from datetime import date, timedelta
from pathlib import Path

import ollama
from pydantic import BaseModel

RULES = ("List what each person agreed to do in this meeting. For due_words, use the exact words that person said "
         "for the deadline.")


class Action(BaseModel):
    owner: str
    task: str
    due_words: str


class Actions(BaseModel):
    items: list[Action]


def extract_actions(notes):
    messages = [
        {"role": "system", "content": RULES},
        {"role": "user", "content": notes},
    ]
    answer = ollama.chat(model="qwen3:8b", messages=messages, think=False, format=Actions.model_json_schema(),
                         options={"temperature": 0, "seed": 42})
    return Actions.model_validate_json(answer.message.content)


def to_date(words, today):
    low = words.lower()
    if "today" in low:
        return today
    if "tomorrow" in low:
        return today + timedelta(days=1)
    numbers = [int(w[:-2]) for w in words.split() if w[:-2].isdigit()]
    for n in range(15):
        day = today + timedelta(days=n)
        if day.strftime("%A").lower() in low and (not numbers or day.day in numbers):
            return day
    return None


def build_list(actions, today):
    """Returns (lines, found, skipped): Markdown lines, the set of (date, first name), and the actions with no date."""
    lines, found, skipped = [], set(), []
    for a in actions.items:
        due = to_date(a.due_words, today)
        if due is None:
            skipped.append(f"{a.owner} | {a.task}")
            continue
        first = a.owner.split()[0]
        lines.append(f"- [ ] {first}: {a.task} (due {due})")
        found.add((str(due), first))
    return lines, found, skipped


def check(found, expected):
    return sorted(expected - found), sorted(found - expected)


def write_list(lines, path, meeting_date):
    Path(path).write_text(f"# Actions, meeting of {meeting_date}\n\n" + "\n".join(lines) + "\n", encoding="utf-8")
