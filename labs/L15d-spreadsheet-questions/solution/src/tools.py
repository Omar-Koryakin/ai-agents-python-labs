"""Fixed computations over the tickets spreadsheet. The model counts nothing itself: it picks a tool and reads its result.
It sees only each tool's name, its description (the docstring) and the types of its inputs."""
import csv
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"


def load():
    with open(DATA / "tickets.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def count_tickets(status: str) -> str:
    """Count the service tickets with this status, open or closed."""
    n = sum(1 for row in load() if row["status"] == status)
    return f"{n} tickets have status {status}."


def hours_total(model: str) -> str:
    """Add up the hours that the service tickets of one pump model (KP-200, KP-350 or KP-500) took."""
    total = sum(float(row["hours"]) for row in load() if row["model"] == model)
    return f"{model} tickets took {total:.1f} hours in total."


def top_issues(n: int) -> str:
    """List the issues that come up most often in the tickets, the top n, with how many tickets each has."""
    common = Counter(row["issue"] for row in load()).most_common(n)
    return f"Top {n} issues: " + ", ".join(f"{issue} ({count})" for issue, count in common) + "."


def total_hours() -> str:
    """Add up the hours that all service tickets of all pump models took together."""
    total = sum(float(row["hours"]) for row in load())
    return f"All tickets took {total:.1f} hours in total."
