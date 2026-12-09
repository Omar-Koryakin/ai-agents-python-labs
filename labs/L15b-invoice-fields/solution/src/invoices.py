"""Invoice fields from text files: the model reads, Python checks the sums and the dates, and flags what is wrong."""
from datetime import date
from pathlib import Path

import ollama
from pydantic import BaseModel

RULES = "Read the invoice and fill in the fields."


class Invoice(BaseModel):
    supplier: str
    number: str
    date: str
    net: float
    vat: float
    total: float


def read_invoice(text):
    messages = [
        {"role": "system", "content": RULES},
        {"role": "user", "content": text},
    ]
    answer = ollama.chat(model="qwen3:8b", messages=messages, think=False, format=Invoice.model_json_schema(),
                         options={"temperature": 0, "seed": 42})
    return Invoice.model_validate_json(answer.message.content)


def read_all(folder):
    """Read every .txt invoice of the folder, in file name order. Returns a list of (file name, Invoice)."""
    return [(path.name, read_invoice(path.read_text(encoding="utf-8"))) for path in sorted(Path(folder).glob("*.txt"))]


def adds_up(invoice):
    return round(invoice.net + invoice.vat, 2) == round(invoice.total, 2)


def date_ok(invoice):
    try:
        day = date.fromisoformat(invoice.date)
    except ValueError:
        return False
    return date(2026, 11, 1) <= day <= date(2026, 11, 30)


def review(invoices):
    """invoices: a list of (file name, Invoice). Returns (good, flagged)."""
    good, flagged, seen = [], {}, set()
    for name, invoice in invoices:
        found = []
        if not adds_up(invoice):
            found.append("does not add up")
        if not date_ok(invoice):
            found.append("bad date")
        if invoice.number in seen:
            found.append("duplicate number")
        seen.add(invoice.number)
        if found:
            flagged[name] = found
        else:
            good.append((name, invoice))
    return good, flagged


def grand_total(good):
    return round(sum(invoice.total for name, invoice in good), 2)
