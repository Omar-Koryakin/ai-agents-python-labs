"""The desk tools. The model sees only each tool's name, its description (the docstring) and its input types.
order_status and open_tickets are right. Task 2: can_promise and quote have a vague description and a bug each."""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"


def rows(name):
    """All rows of one CSV file in the data folder, as dictionaries."""
    with open(DATA / f"{name}.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def order_status(order_id: int) -> str:
    """Look up one order by its number and return the company, the pump model and quantity, the status, the promised date and the ship date."""
    for row in rows("orders"):
        if row["order_id"] == str(order_id):
            return (f"Order {order_id}: {row['qty']} x {row['model']} for {row['company']}, status {row['status']}, "
                    f"promised {row['promised_date']}, shipped {row['ship_date'] or 'not yet'}.")
    return f"No order {order_id}."


def can_promise(model: str, qty: int) -> str:
    """Look up pumps."""
    # Task 2: write a description (one full sentence) that says what the tool answers and for which question it is the right one.
    for row in rows("stock"):
        if row["model"] == model:
            # Task 2: the pumps on hand are not all free to sell: some are reserved for orders already promised.
            if qty <= int(row["on_hand"]):
                return f"Yes: {row['on_hand']} {model} on hand."
            return f"No: only {row['on_hand']} {model} on hand, next delivery {row['next_delivery']}."
    return f"No stock line for {model}."


def quote(model: str, qty: int) -> str:
    """Look up pumps and prices."""
    # Task 2: write a better description, and see the bug: the delivery fee is charged once for the order, not for each pump.
    for row in rows("prices"):
        if row["model"] == model:
            total = qty * (float(row["list_price"]) + float(row["delivery_fee"]))
            return f"{qty} x {model}: {total:.2f} dollars, delivery included."
    return f"No price for {model}."


def open_tickets(model: str) -> str:
    """Count the open service tickets of one pump model and list their numbers."""
    found = [row["ticket_id"] for row in rows("tickets") if row["model"] == model and row["status"] == "open"]
    return f"{model}: {len(found)} open tickets ({', '.join(found)})."
