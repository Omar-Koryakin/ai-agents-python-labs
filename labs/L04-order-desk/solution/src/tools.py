"""The order desk tools. The model never sees the code inside a tool: only its name, its description (the docstring)
and the types of its inputs. So every description says what the tool does and what it returns."""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"


def rows(name):
    """All rows of one CSV file in the data folder, as dictionaries."""
    with open(DATA / f"{name}.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def order_status(order_id: int) -> str:
    """Look up one order by its number and return the company, the pump model and quantity, the status, the ship date and the promised date."""
    for row in rows("orders"):
        if row["order_id"] == str(order_id):
            return (f"Order {order_id}: {row['qty']} x {row['model']} for {row['company']}, "
                    f"status {row['status']}, shipped {row['ship_date'] or 'not yet'}, promised {row['promised_date']}.")
    return f"No order {order_id}."


def stock_level(model: str) -> str:
    """Return how many pumps of one model (KP-200, KP-350 or KP-500) are on hand and how many are free to sell."""
    for row in rows("stock"):
        if row["model"] == model:
            free = int(row["on_hand"]) - int(row["reserved"])
            return f"{model}: {row['on_hand']} on hand, {row['reserved']} reserved, {free} free to sell."
    return f"No model {model}."


def price_of(model: str) -> str:
    """Return the list price of one pump model, the delivery fee per order and the lead time in days."""
    for row in rows("prices"):
        if row["model"] == model:
            return (f"{model}: list price {row['list_price']} dollars each, delivery fee {row['delivery_fee']} dollars "
                    f"per order, {row['lead_days_in_stock']} days from stock, {row['lead_days_backorder']} days on backorder.")
    return f"No model {model}."


def last_order(company: str) -> str:
    """Find the most recent order of one company by its name and return its number, model, quantity and status."""
    found = [row for row in rows("orders") if row["company"] == company]
    if not found:
        return f"No orders for {company}."
    row = max(found, key=lambda r: r["order_date"])
    return f"Last order of {company}: {row['order_id']}, {row['qty']} x {row['model']}, status {row['status']}."
