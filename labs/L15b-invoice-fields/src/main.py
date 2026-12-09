"""The finished program, built from your functions. Press Run to read the six invoices and print the review."""
from pathlib import Path

from invoices import grand_total, read_all, review

HERE = Path(__file__).resolve().parent

invoices = read_all(HERE / "data" / "invoices")
good, flagged = review(invoices)

for name, invoice in invoices:
    print(name, invoice.number, invoice.date, invoice.total, "| " + ", ".join(flagged[name]) if name in flagged else "| ok")
print("good invoices:", len(good), "| flagged:", len(flagged))
print("grand total of the good invoices:", grand_total(good))
