"""The desk tools. The model sees only each tool's name, its description (the docstring) and its input types."""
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
    """Say whether Kestrel can ship a quantity of pumps of one model from stock today, counting only the pumps that are free to sell."""
    for row in rows("stock"):
        if row["model"] == model:
            free = int(row["on_hand"]) - int(row["reserved"])
            if qty <= free:
                return f"Yes: {free} {model} free to sell."
            return f"No: only {free} {model} free to sell, next delivery {row['next_delivery']}."
    return f"No stock line for {model}."


def quote(model: str, qty: int) -> str:
    """Give the total price in dollars of a quantity of pumps of one model, what they cost with the delivery fee charged once."""
    for row in rows("prices"):
        if row["model"] == model:
            total = qty * float(row["list_price"]) + float(row["delivery_fee"])
            return f"{qty} x {model}: {total:.2f} dollars, delivery included."
    return f"No price for {model}."


def open_tickets(model: str) -> str:
    """Count the open service tickets of one pump model and list their numbers."""
    found = [row["ticket_id"] for row in rows("tickets") if row["model"] == model and row["status"] == "open"]
    return f"{model}: {len(found)} open tickets ({', '.join(found)})."
