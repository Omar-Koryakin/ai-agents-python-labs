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


FINISHED = ("shipped", "delivered", "cancelled")


def log_action(message):
    """Add one line to the log file LOG_PATH: the time, then " | ", then the message."""
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(f"{stamp} | {message}\n")


def confirmed(question):
    """Ask the person (call confirm(question)), write the question and the answer to the log, return True or False."""
    log_action("asked: " + question)
    answer = confirm(question)
    yes = answer is True
    log_action("answer: " + ("yes" if yes else "no"))
    return yes


def cancel_order(order_id: int) -> str:
    """Cancel one order by its number, but only while it is not shipped and only after a person has confirmed it."""
    all_rows = rows("orders")
    order = next((r for r in all_rows if r["order_id"] == str(order_id)), None)
    if order is None:
        log_action(f"cancel_order {order_id}: no such order")
        return f"No order {order_id}."
    if order["status"] in FINISHED:
        log_action(f"cancel_order {order_id}: refused, already {order['status']}")
        return f"Order {order_id} cannot be cancelled: it is already {order['status']}."
    if not confirmed(f"Cancel order {order_id} ({order['qty']} x {order['model']} for {order['company']})?"):
        log_action(f"cancel_order {order_id}: not cancelled")
        return f"Order {order_id} was not cancelled. The person said no."
    order["status"] = "cancelled"
    save_rows("orders", all_rows)
    log_action(f"cancel_order {order_id}: cancelled")
    return f"Order {order_id} is cancelled."


def change_promised_date(order_id: int, new_date: str) -> str:
    """Move the promised delivery date of one order that is not shipped to a new date such as 2026-12-12, after a person has confirmed it."""
    try:
        date.fromisoformat(new_date)
    except ValueError:
        log_action(f"change_promised_date {order_id}: '{new_date}' is not a date")
        return f"'{new_date}' is not a date. Use the form 2026-12-05."
    all_rows = rows("orders")
    order = next((r for r in all_rows if r["order_id"] == str(order_id)), None)
    if order is None:
        log_action(f"change_promised_date {order_id}: no such order")
        return f"No order {order_id}."
    if order["status"] in FINISHED:
        log_action(f"change_promised_date {order_id}: refused, already {order['status']}")
        return f"Order {order_id} cannot change its date: it is already {order['status']}."
    old = order["promised_date"]
    if not confirmed(f"Move the promised date of order {order_id} from {old} to {new_date}?"):
        log_action(f"change_promised_date {order_id}: kept {old}")
        return f"Order {order_id} keeps its promised date {old}. The person said no."
    order["promised_date"] = new_date
    save_rows("orders", all_rows)
    log_action(f"change_promised_date {order_id}: {old} to {new_date}")
    return f"Order {order_id} now has the promised date {new_date}."


NEEDS_YES = ["cancel_order", "change_promised_date"]
