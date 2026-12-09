"""The order desk tools. The model never sees the code inside a tool: only its name, its description (the docstring)
and the types of its inputs. So every description says what the tool does and what it returns."""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"


def rows(name):
    """All rows of one CSV file in the data folder, as dictionaries."""
    with open(DATA / f"{name}.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# A finished tool, as an example: a clear name, one sentence that says what comes back, a type for the input.
def order_status(order_id: int) -> str:
    """Look up one order by its number and return the company, the pump model and quantity, the status, the ship date and the promised date."""
    for row in rows("orders"):
        if row["order_id"] == str(order_id):
            return (f"Order {order_id}: {row['qty']} x {row['model']} for {row['company']}, "
                    f"status {row['status']}, shipped {row['ship_date'] or 'not yet'}, promised {row['promised_date']}.")
    return f"No order {order_id}."


# Task 1: write the description (one full sentence) and the body of the next two tools.
# data/stock.csv has the columns model, warehouse, on_hand, reserved, next_delivery, next_qty.
# Free to sell = on_hand minus reserved. Return exactly: "KP-200: 46 on hand, 12 reserved, 34 free to sell."
# For a model that is not in the file, return: "No model KP-999."
def stock_level(model: str) -> str:
    """TODO: one sentence that tells the model what this tool does and what it returns."""
    raise NotImplementedError("Task 1: write stock_level")


# data/prices.csv has the columns model, list_price, delivery_fee, lead_days_in_stock, lead_days_backorder.
# Return one sentence with the list price, the delivery fee and both lead times, for example:
# "KP-350: list price 1890.00 dollars each, delivery fee 60.00 dollars per order, 3 days from stock, 14 days on backorder."
def price_of(model: str) -> str:
    """TODO: one sentence that tells the model what this tool does and what it returns."""
    raise NotImplementedError("Task 1: write price_of")


# Task 3 (your turn): a tool for "What is the last order of Rahman Building Services?"
# Find all orders of the company (column company), take the one with the latest order_date, and return:
# "Last order of Rahman Building Services: 11198, 2 x KP-200, status processing."
# A company with no orders returns: "No orders for Nobody Ltd."
def last_order(company: str) -> str:
    """TODO: one sentence that tells the model what this tool does and what it returns."""
    raise NotImplementedError("Task 3: write last_order")
