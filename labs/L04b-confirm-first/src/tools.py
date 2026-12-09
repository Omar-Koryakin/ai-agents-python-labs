"""The order desk tools, with write tools that ask a person first. Every question, answer and change goes in the log.

The model never sees the code inside a tool: only its name, its description (the docstring) and the types of its inputs.
"""
import csv
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
LOG_PATH = HERE / "desk.log"


def rows(name):
    """All rows of one CSV file in the data folder, as dictionaries."""
    with open(DATA / f"{name}.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save_rows(name, new_rows):
    """Write the rows back to the CSV file, with the same columns."""
    with open(DATA / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(new_rows[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(new_rows)


def ask_person(question):
    """The real confirm: stop and wait for a person to type y or n. Only y counts as yes."""
    return input(question + " y/n ").strip().lower() == "y"


# The tools below call confirm(question). Tests and main.py swap it for a fake person; on your PC it is ask_person.
confirm = ask_person


def order_status(order_id: int) -> str:
    """Look up one order by its number and return the company, the pump model and quantity, the status and the promised date."""
    for row in rows("orders"):
        if row["order_id"] == str(order_id):
            return (f"Order {order_id}: {row['qty']} x {row['model']} for {row['company']}, "
                    f"status {row['status']}, promised {row['promised_date']}.")
    return f"No order {order_id}."


# Task 1: the log and the question.
def log_action(message):
    """Add one line to the log file LOG_PATH: the time, then " | ", then the message."""
    # Open LOG_PATH in append mode ("a") with encoding="utf-8", so every call adds a line and nothing is lost.
    # The time: datetime.now().strftime("%Y-%m-%d %H:%M:%S"), for example "2026-11-27 09:30:00 | asked: ..."
    raise NotImplementedError("Task 1: write log_action")


def confirmed(question):
    """Ask the person (call confirm(question)), write the question and the answer to the log, return True or False."""
    # log_action("asked: " + question), then the answer, then log_action("answer: yes") or log_action("answer: no").
    # Only an answer that is exactly True counts as yes. False, None or anything else counts as no.
    raise NotImplementedError("Task 1: write confirmed")


# Task 2: a tool that changes data. Write the description (one full sentence that says it needs a person's yes)
# and the body.
def cancel_order(order_id: int) -> str:
    """TODO: one sentence that tells the model what this tool does and that a person must confirm it."""
    # 1. Find the order in rows("orders"). Not found: log it and return "No order 99999."  (no question asked)
    # 2. A shipped, delivered or cancelled order cannot be cancelled. Log it and return, without asking anyone:
    #    "Order 10422 cannot be cancelled: it is already shipped."
    # 3. Ask: confirmed(f"Cancel order {order_id} ({qty} x {model} for {company})?")
    #    A no: log it and return "Order 11198 was not cancelled. The person said no."   (nothing changes)
    # 4. A yes: set the status to "cancelled", save_rows("orders", all_rows), log the change and return
    #    "Order 11198 is cancelled."
    raise NotImplementedError("Task 2: write cancel_order")


# Task 3 (your turn): a second tool that changes data, with the same care.
# change_promised_date(order_id, new_date): new_date looks like "2026-12-12".
# - not a real date (date.fromisoformat raises ValueError): return "'tomorrow' is not a date. Use the form 2026-12-05."
#   and ask nobody.
# - no such order: "No order 99999."
# - shipped, delivered or cancelled: "Order 10422 cannot change its date: it is already shipped."
# - ask: confirmed(f"Move the promised date of order {order_id} from {old} to {new_date}?")
#   no:  "Order 11190 keeps its promised date 2026-12-05. The person said no."
#   yes: change the column promised_date, save, log it, and return "Order 11190 now has the promised date 2026-12-12."
# Log every outcome with log_action.
def change_promised_date(order_id: int, new_date: str) -> str:
    """TODO: one sentence that tells the model what this tool does and that a person must confirm it."""
    raise NotImplementedError("Task 3: write change_promised_date")


# Your turn, second part: which tools change something and need a yes? Put their names in this list.
NEEDS_YES = []
