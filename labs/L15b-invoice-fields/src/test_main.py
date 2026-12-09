"""Checks for the lab. Open this file and press Test: each check says what it expects when it fails."""
import unittest
from pathlib import Path
from unittest import mock

import ollama
from pydantic import ValidationError

import invoices

FOLDER = Path(__file__).resolve().parent / "data" / "invoices"


def need(name, task):
    thing = getattr(invoices, name, None)
    if thing is None:
        raise AssertionError(f"invoices.py needs a class {name} (Task {task})")
    return thing


def make(number="AV-1", date="2026-11-10", net=100.0, vat=20.0, total=120.0):
    return need("Invoice", 1)(supplier="Alder Valves", number=number, date=date, net=net, vat=vat, total=total)


class Task1Reading(unittest.TestCase):
    def test_invoice_has_six_fields(self):
        self.assertEqual(set(need("Invoice", 1).model_fields), {"supplier", "number", "date", "net", "vat", "total"})

    def test_money_is_a_number_not_text(self):
        with self.assertRaises(ValidationError, msg="net, vat and total must be float"):
            make(net="a lot")

    def test_read_invoice_fills_the_form(self):
        text = (FOLDER / "inv_02.txt").read_text(encoding="utf-8")
        invoice = invoices.read_invoice(text)
        self.assertIsInstance(invoice, need("Invoice", 1), "return the Invoice object, not the text")
        self.assertEqual((invoice.supplier, invoice.number, invoice.date), ("Brightline Motors", "BM-8807", "2026-11-27"))
        self.assertEqual((invoice.net, invoice.vat, invoice.total), (867.6, 173.52, 1041.12))

    def test_the_call_uses_the_form_as_format(self):
        text = (FOLDER / "inv_01.txt").read_text(encoding="utf-8")
        with mock.patch("ollama.chat", wraps=ollama.chat) as spy:
            invoices.read_invoice(text)
        kwargs = spy.call_args.kwargs
        self.assertEqual(kwargs.get("format"), need("Invoice", 1).model_json_schema(), "pass format=Invoice.model_json_schema()")
        self.assertEqual(kwargs["messages"][-1], {"role": "user", "content": text}, "the invoice text is the user message")

    def test_read_all_reads_every_file_in_order(self):
        pairs = invoices.read_all(FOLDER)
        self.assertEqual([name for name, invoice in pairs], [f"inv_0{n}.txt" for n in range(1, 7)])
        self.assertEqual(pairs[2][1].number, "CC-8814")


class Task2Checks(unittest.TestCase):
    def test_a_sum_that_is_right(self):
        self.assertTrue(invoices.adds_up(make(net=100.0, vat=20.0, total=120.0)))

    def test_the_binary_decimals_trap(self):
        self.assertTrue(invoices.adds_up(make(net=867.6, vat=173.52, total=1041.12)),
                        "867.6 + 173.52 is 1041.1200000000001 in Python: round both sides to 2 decimals")

    def test_a_wrong_total(self):
        self.assertFalse(invoices.adds_up(make(net=931.0, vat=186.2, total=1171.2)), "931.00 + 186.20 is 1117.20, not 1171.20")

    def test_real_dates_in_november(self):
        self.assertTrue(invoices.date_ok(make(date="2026-11-01")))
        self.assertTrue(invoices.date_ok(make(date="2026-11-30")))

    def test_a_day_that_does_not_exist(self):
        self.assertFalse(invoices.date_ok(make(date="2026-11-31")), "there is no 31st of November: fromisoformat raises ValueError")

    def test_dates_outside_the_batch_or_in_another_format(self):
        self.assertFalse(invoices.date_ok(make(date="2026-12-02")), "the batch is November: 2026-11-01 to 2026-11-30")
        self.assertFalse(invoices.date_ok(make(date="2025-11-15")))
        self.assertFalse(invoices.date_ok(make(date="27/11/2026")))


class Task3Review(unittest.TestCase):
    def test_the_six_invoices(self):
        good, flagged = invoices.review(invoices.read_all(FOLDER))
        self.assertEqual([name for name, invoice in good], ["inv_01.txt", "inv_02.txt", "inv_05.txt"])
        self.assertEqual(flagged, {"inv_03.txt": ["does not add up"], "inv_04.txt": ["bad date"],
                                   "inv_06.txt": ["duplicate number"]})

    def test_several_problems_in_one_invoice(self):
        pairs = [("a.txt", make(number="X-1")), ("b.txt", make(number="X-1", date="2026-13-01", total=999.0))]
        good, flagged = invoices.review(pairs)
        self.assertEqual([name for name, invoice in good], ["a.txt"], "the first invoice with a number stays good")
        self.assertEqual(flagged, {"b.txt": ["does not add up", "bad date", "duplicate number"]})

    def test_nothing_flagged_when_all_is_well(self):
        good, flagged = invoices.review([("a.txt", make(number="X-1")), ("b.txt", make(number="X-2"))])
        self.assertEqual(len(good), 2)
        self.assertEqual(flagged, {})

    def test_grand_total_of_the_good_invoices(self):
        good, flagged = invoices.review(invoices.read_all(FOLDER))
        self.assertEqual(invoices.grand_total(good), 1612.32, "283.20 + 1041.12 + 288.00, rounded to 2 decimals")


if __name__ == "__main__":
    unittest.main()
