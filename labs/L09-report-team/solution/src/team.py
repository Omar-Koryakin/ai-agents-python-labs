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


def week_range(week, year=2026):
    """The first and the last day of a week (Monday to Sunday) as two text dates, for example ("2026-11-09", "2026-11-15")."""
    return date.fromisocalendar(year, week, 1).isoformat(), date.fromisocalendar(year, week, 7).isoformat()


def week_facts(week):
    """The facts of one week as one text, read from orders.csv and tickets.csv."""
    first, last = week_range(week)
    before_first, before_last = week_range(week - 1)
    now = rows("orders.csv", "order_date", first, last)
    before = rows("orders.csv", "order_date", before_first, before_last)
    tickets = rows("tickets.csv", "opened", first, last)
    models = ", ".join(f"{model} {count}" for model, count in sorted(Counter(r["model"] for r in now).items()))
    still_open = sum(r["status"] == "open" for r in tickets)
    return (f"Week {week}: {len(now)} orders, ${sales(now):,.0f} in sales. "
            f"Week {week - 1}: {len(before)} orders, ${sales(before):,.0f} in sales. "
            f"Orders by model in week {week}: {models}. "
            f"Support tickets opened in week {week}: {len(tickets)}, still open: {still_open}.")


def writer(facts, draft="", notes=""):
    """The writer agent. Return a report."""
    text = "Facts: " + facts
    if notes:
        text += "\n\nYour last report:\n" + draft + "\n\nReviewer notes: " + notes
        text += "\nWrite the report again and fix the notes."
    return ask(WRITER, text)


def reviewer(facts, draft):
    """The reviewer agent: APPROVED, or NOTES: and one sentence."""
    return ask(REVIEWER, "Facts: " + facts + "\n\nReport to check: " + draft)


def approved(notes):
    """True when the reviewer's answer starts with APPROVED."""
    return notes.strip().upper().startswith("APPROVED")


def run_team(facts, max_rounds=2):
    """The writer writes, the reviewer checks. Repeat until the reviewer approves or max_rounds rounds are done."""
    draft, notes, rounds = "", "", 0
    while rounds < max_rounds:
        draft = writer(facts, draft, notes)
        notes = reviewer(facts, draft)
        rounds += 1
        if approved(notes):
            break
    return {"draft": draft, "notes": notes, "rounds": rounds, "approved": approved(notes)}


def supervisor(state):
    """Ask the supervisor model which worker is next."""
    summary = ("Task: " + state["task"] + "\nFacts found: " + (state["facts"] or "none yet")
               + "\nReport written: " + (state["report"] or "none yet"))
    word = ask(SUPERVISOR, summary).strip().lower().rstrip(".")
    return word if word in ("data", "writer", "done") else "unknown"


def run_boss(task, week, max_steps=6):
    """Run the team under the supervisor. Return (state, path)."""
    state = {"task": task, "facts": "", "report": "", "result": None}
    path = []
    for _ in range(max_steps):
        choice = supervisor(state)
        path.append(choice)
        if choice == "data":
            state["facts"] = week_facts(week)
        elif choice == "writer":
            result = run_team(state["facts"])
            state["report"] = result["draft"]
            state["result"] = result
        else:
            break
    return state, path


def save_report(folder, week, result):
    """Save the report as Markdown in folder/week_<number>.md (create the folder) and return the file path."""
    if result["approved"]:
        status = f"Reviewer: approved after {result['rounds']} rounds."
    else:
        status = f"Reviewer: NOT approved after {result['rounds']} rounds. A person must read this report before it is sent."
    Path(folder).mkdir(parents=True, exist_ok=True)
    path = Path(folder) / f"week_{week}.md"
    path.write_text(f"# Weekly report, week {week}\n\n{result['draft']}\n\n{status}\n", encoding="utf-8")
    return path
