"""The weekly report team: a data worker, a writer, a reviewer and a supervisor. Plain Python, one model call per agent."""
import csv
from collections import Counter
from datetime import date
from pathlib import Path

import ollama

MODEL = "qwen3:8b"
OPTIONS = {"temperature": 0, "seed": 42}
DATA = Path(__file__).resolve().parent / "data"

WRITER = "You write the weekly report for Hana Mori at Kestrel Pumps. Use only the facts you are given. Write at most 4 short sentences."
REVIEWER = ("You are a strict reviewer. Does the report say whether sales went up or down compared with the week before, "
            "and how many tickets are still open? If something is missing, reply: NOTES: and one sentence asking for it. "
            "If both are there, reply APPROVED.")
SUPERVISOR = ("You are the supervisor of a small team. Workers: data (reads the orders and tickets files) and writer "
              "(writes the report and has it checked). Rules: if the facts are none yet, reply data. If the facts are there "
              "and the report is none yet, reply writer. If the report is written, reply done. Reply with exactly one word.")


def ask(rules, text, think=False):
    """One agent is one model call: its rules as the system message, its work as the user message."""
    messages = [{"role": "system", "content": rules}, {"role": "user", "content": text}]
    answer = ollama.chat(model=MODEL, messages=messages, think=think, options=OPTIONS)
    return answer.message.content.strip()


def rows(name, column, first, last):
    """The rows of one CSV file whose column lies between first and last (dates as text, such as 2026-11-09)."""
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if first <= r[column] <= last]


def sales(order_rows):
    """The sales of some order rows in dollars: quantity times unit price, added up."""
    return sum(int(r["qty"]) * float(r["unit_price"]) for r in order_rows)


# Task 1: the data worker. It needs no model: counting rows is a job for code.
def week_range(week, year=2026):
    """The first and the last day of a week (Monday to Sunday) as two text dates, for example ("2026-11-09", "2026-11-15")."""
    # date.fromisocalendar(year, week, 1) is the Monday of the week, and (year, week, 7) is the Sunday.
    # .isoformat() turns a date into text like "2026-11-09".
    raise NotImplementedError("Task 1: write week_range")


def week_facts(week):
    """The facts of one week as one text, read from orders.csv and tickets.csv. Exactly this shape (week 46):

    "Week 46: 27 orders, $95,810 in sales. Week 45: 27 orders, $77,240 in sales. Orders by model in week 46:
     KP-200 14, KP-350 10, KP-500 3. Support tickets opened in week 46: 7, still open: 4."      (one line)
    """
    # Use week_range for this week and for week - 1, rows("orders.csv", "order_date", ...) and sales(...),
    # an order count per model (Counter, sorted by model name), and rows("tickets.csv", "opened", ...) whose
    # status is "open" for the tickets still open. Money: f"${total:,.0f}".
    raise NotImplementedError("Task 1: write week_facts")


# Task 2: the writer and the reviewer, and the loop between them with a round limit.
def writer(facts, draft="", notes=""):
    """The writer agent. Return a report. The text it receives is "Facts: " + facts. On a second try it also receives
    its last report and the reviewer's notes, so it can fix them:

        "Facts: <facts>\\n\\nYour last report:\\n<draft>\\n\\nReviewer notes: <notes>\\nWrite the report again and fix the notes."
    """
    raise NotImplementedError("Task 2: write writer")


def reviewer(facts, draft):
    """The reviewer agent. It receives "Facts: " + facts + "\\n\\nReport to check: " + draft and returns its answer:
    APPROVED, or NOTES: and one sentence."""
    raise NotImplementedError("Task 2: write reviewer")


def approved(notes):
    """True when the reviewer's answer starts with APPROVED (any capitals, spaces around it allowed). NOTES is False."""
    raise NotImplementedError("Task 2: write approved")


def run_team(facts, max_rounds=2):
    """The writer writes, the reviewer checks. Repeat until the reviewer approves or max_rounds rounds are done.

    Every round: draft = writer(facts, draft, notes), then notes = reviewer(facts, draft). The writer gets the last draft
    and the last notes. Return {"draft": last report, "notes": last reviewer answer, "rounds": rounds done, "approved": True or False}.
    """
    raise NotImplementedError("Task 2: write run_team")


# Task 3 (your turn): the supervisor sends the work to the worker that fits, and the report is saved.
def supervisor(state):
    """Ask the supervisor model which worker is next. state has "task", "facts" and "report" (empty text when not there yet).

    The user message is three lines: "Task: <task>", "Facts found: <facts, or none yet>", "Report written: <report, or none yet>".
    Return the answer as one lower-case word without spaces or a full stop: "data", "writer" or "done".
    Any other word is not a worker: return "unknown".
    """
    raise NotImplementedError("Task 3: write supervisor")


def run_boss(task, week, max_steps=6):
    """Run the team under the supervisor. Start with state = {"task": task, "facts": "", "report": "", "result": None}.
    Each step, ask supervisor(state), add the word to the path list, then:
      data   -> state["facts"] = week_facts(week)
      writer -> result = run_team(state["facts"]); state["report"] = result["draft"]; state["result"] = result
      anything else (done, unknown) -> stop
    Never run more than max_steps steps. Return (state, path)."""
    raise NotImplementedError("Task 3: write run_boss")


def save_report(folder, week, result):
    """Save the report as Markdown in folder/week_<number>.md (create the folder) and return the file path. The file is:

    "# Weekly report, week 46\\n\\n<draft>\\n\\nReviewer: approved after 2 rounds.\\n"
    or, when result["approved"] is False:
    "# Weekly report, week 47\\n\\n<draft>\\n\\nReviewer: NOT approved after 2 rounds. A person must read this report before it is sent.\\n"
    """
    raise NotImplementedError("Task 3: write save_report")
