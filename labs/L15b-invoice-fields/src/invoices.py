"""Invoice fields from text files: the model reads, Python checks the sums and the dates, and flags what is wrong.
The invoices are the text that a PDF reader gives you (pypdf did that in the lesson), saved as .txt files in data/invoices."""
from datetime import date
from pathlib import Path

import ollama
from pydantic import BaseModel

RULES = "Read the invoice and fill in the fields."


# Task 1: the form and the reading.
# Invoice: supplier, number and date are text; net, vat and total are float (money has decimals).
#
# read_invoice(text): messages are the system message RULES and the invoice text as the user message. Call
#   ollama.chat(model="qwen3:8b", messages=..., think=False, format=Invoice.model_json_schema(),
#               options={"temperature": 0, "seed": 42})
#   and return Invoice.model_validate_json(answer.message.content).
#
# read_all(folder): read every .txt file of the folder, in file name order, and return a list of pairs
#   (file name, Invoice), for example ("inv_01.txt", Invoice(...)). path.name is the file name.
def read_invoice(text):
    raise NotImplementedError("Task 1: write the Invoice form and read_invoice")


def read_all(folder):
    raise NotImplementedError("Task 1: write read_all")


# Task 2: the checks. Both take an Invoice and return True or False.
# adds_up: net plus vat equals total. Careful: 867.6 + 173.52 is 1041.1200000000001 in Python, so round both sides to 2 decimals.
# date_ok: the date is a real calendar day (date.fromisoformat raises ValueError for 2026-11-31 or for 27/11/2026)
#          and it falls in the November batch: from 2026-11-01 to 2026-11-30.
def adds_up(invoice):
    raise NotImplementedError("Task 2: write adds_up")


def date_ok(invoice):
    raise NotImplementedError("Task 2: write date_ok")


# Task 3 (your turn): flag the bad invoices.
# review(invoices): invoices is a list of (file name, Invoice). Walk through it and return two things:
#   good:    the pairs that have no problem, in the same order
#   flagged: a dictionary from file name to the list of its problems, written exactly like this and in this order:
#            "does not add up", "bad date", "duplicate number"
#            An invoice number that already appeared on an EARLIER invoice is a duplicate: the first one stays, the later one is flagged.
# grand_total(good): the sum of the totals of the good invoices, rounded to 2 decimals.
def review(invoices):
    raise NotImplementedError("Task 3: write review")


def grand_total(good):
    raise NotImplementedError("Task 3: write grand_total")
