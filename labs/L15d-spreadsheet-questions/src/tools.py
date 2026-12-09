"""Fixed computations over the tickets spreadsheet. The model counts nothing itself: it picks a tool and reads its result.
It sees only each tool's name, its description (the docstring) and the types of its inputs."""
import csv
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"


def load():
    """All rows of data/tickets.csv as dictionaries. The columns are ticket_id, opened, customer_id, model, issue, status, hours."""
    with open(DATA / "tickets.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# Task 1: write the body and a one-sentence description of the next two tools.
# count_tickets: how many tickets have this status (open or closed). Return exactly: "6 tickets have status open."
def count_tickets(status: str) -> str:
    """TODO: one sentence that tells the model what this tool does and what it returns."""
    raise NotImplementedError("Task 1: write count_tickets")


# hours_total: the sum of the column hours (a number with decimals) for one pump model.
# Return exactly, with one decimal: "KP-350 tickets took 234.5 hours in total."
def hours_total(model: str) -> str:
    """TODO: one sentence that tells the model what this tool does and what it returns."""
    raise NotImplementedError("Task 1: write hours_total")


# Task 3 (your turn): two more tools, each with its own one-sentence description.
# top_issues(n): the n issues with the most tickets, most common first. Counter(...).most_common(n) does the work.
#                Return exactly: "Top 3 issues: low pressure (56), leak (48), maintenance (47)."
# total_hours(): the hours of all tickets together. Return exactly: "All tickets took 823.5 hours in total."
def top_issues(n: int) -> str:
    """TODO: one sentence that tells the model what this tool does and what it returns."""
    raise NotImplementedError("Task 3: write top_issues")


def total_hours() -> str:
    """TODO: one sentence that tells the model what this tool does and what it returns."""
    raise NotImplementedError("Task 3: write total_hours")
