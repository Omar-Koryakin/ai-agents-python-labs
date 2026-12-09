"""The setup check for a Kestrel PC. Press Run with this file open."""
from functools import partial
from pathlib import Path

from check_setup import check_python, check_package, check_folder, check_csv, run_checks, verdict

DATA = Path(__file__).resolve().parent / "data"

checks = [
    partial(check_python, (3, 10)),
    partial(check_package, "pydantic"),
    partial(check_folder, DATA),
    partial(check_csv, DATA / "orders.csv", ["order_id", "order_date", "company", "model", "qty", "unit_price", "status"]),
    partial(check_csv, DATA / "stock.csv", ["model", "on_hand", "reserved"]),
    partial(check_csv, DATA / "prices.csv", ["model", "list_price", "delivery_fee"]),
    partial(check_csv, DATA / "customers.csv", ["customer_id", "name", "company", "email"]),
]

lines, problems = run_checks(checks)
for line in lines:
    print(line)
print()
print(verdict(problems))
