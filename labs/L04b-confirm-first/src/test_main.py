"""Checks for the lab. Open this file and press Test: each check says what it expects when it fails."""
import csv
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import tools
from agent import run_agent
from tools import NEEDS_YES, cancel_order, change_promised_date, confirmed, log_action, order_status

HEADER = ["order_id", "order_date", "customer_id", "company", "model", "qty", "unit_price", "promised_date",
          "ship_date", "status", "region"]
SMALL = [
    ["10422", "2026-11-09", "C001", "Rahman Building Services", "KP-350", "2", "1890.00", "2026-11-20", "2026-11-19", "shipped", "East"],
    ["11190", "2026-11-21", "C045", "Mensah Plumbing", "KP-200", "1", "640.00", "2026-12-05", "", "processing", "North"],
    ["11198", "2026-11-24", "C001", "Rahman Building Services", "KP-200", "2", "640.00", "2026-12-08", "", "processing", "East"],
    ["10024", "2026-01-12", "C052", "Okoye Facilities", "KP-200", "5", "640.00", "2026-01-19", "", "cancelled", "East"],
]


class FakePerson:
    """Stands in for confirm: remembers every question and gives a fixed answer."""

    def __init__(self, answer):
        self.answer = answer
        self.questions = []

    def __call__(self, question):
        self.questions.append(question)
        return self.answer


class DeskCase(unittest.TestCase):
    """A small orders file and a log in a temporary folder, and a fake person, for every test."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        (root / "data").mkdir()
        with open(root / "data" / "orders.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(HEADER)
            writer.writerows(SMALL)
        for target, value in [("DATA", root / "data"), ("LOG_PATH", root / "desk.log")]:
            patcher = mock.patch.object(tools, target, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.log = root / "desk.log"

    def person(self, answer):
        fake = FakePerson(answer)
        patcher = mock.patch.object(tools, "confirm", fake)
        patcher.start()
        self.addCleanup(patcher.stop)
        return fake

    def order(self, order_id):
        with open(Path(self.tmp.name) / "data" / "orders.csv", newline="", encoding="utf-8") as f:
            return next(r for r in csv.DictReader(f) if r["order_id"] == order_id)

    def log_text(self):
        return self.log.read_text(encoding="utf-8") if self.log.exists() else ""


class Task1LogAndAsk(DeskCase):
    def test_log_line_has_time_and_message(self):
        log_action("hello desk")
        lines = self.log_text().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertRegex(lines[0], r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} \| hello desk$",
                         "a line is the time, then ' | ', then the message")

    def test_log_appends_and_never_overwrites(self):
        log_action("first")
        log_action("second")
        lines = self.log_text().splitlines()
        self.assertEqual(len(lines), 2, "open the file in append mode ('a'): a log that forgets lines is no log")
        self.assertTrue(lines[0].endswith("first") and lines[1].endswith("second"))

    def test_confirmed_yes(self):
        fake = self.person(True)
        self.assertIs(confirmed("Cancel order 1?"), True)
        self.assertEqual(fake.questions, ["Cancel order 1?"], "the person must get the question exactly as written")

    def test_confirmed_no(self):
        self.person(False)
        self.assertIs(confirmed("Cancel order 1?"), False)

    def test_anything_but_yes_counts_as_no(self):
        for odd in (None, "y", "yes", 0):
            self.person(odd)
            self.assertIs(confirmed("Cancel order 1?"), False, f"an answer of {odd!r} is not exactly True, so it counts as no")

    def test_question_and_answer_are_logged(self):
        self.person(True)
        confirmed("Cancel order 7?")
        text = self.log_text()
        self.assertIn("asked: Cancel order 7?", text)
        self.assertIn("answer: yes", text)
        self.person(False)
        confirmed("Cancel order 8?")
        self.assertIn("answer: no", self.log_text())


class Task2Cancel(DeskCase):
    def test_yes_cancels_and_writes_the_file(self):
        fake = self.person(True)
        self.assertEqual(cancel_order(11198), "Order 11198 is cancelled.")
        self.assertEqual(self.order("11198")["status"], "cancelled", "after a yes the status in the file changes")
        self.assertEqual(self.order("11190")["status"], "processing", "no other order may change")
        self.assertEqual(len(fake.questions), 1)
        self.assertIn("11198", fake.questions[0], "the question names the order")
        self.assertIn("Rahman Building Services", fake.questions[0], "the person sees who the order is for")

    def test_no_changes_nothing(self):
        self.person(False)
        self.assertEqual(cancel_order(11198), "Order 11198 was not cancelled. The person said no.")
        self.assertEqual(self.order("11198")["status"], "processing", "a no must leave the file as it was")

    def test_shipped_order_is_refused_without_asking(self):
        fake = self.person(True)
        self.assertEqual(cancel_order(10422), "Order 10422 cannot be cancelled: it is already shipped.")
        self.assertEqual(fake.questions, [], "do not bother a person with something that cannot be done")
        self.assertEqual(self.order("10422")["status"], "shipped")

    def test_already_cancelled_is_refused(self):
        self.person(True)
        self.assertEqual(cancel_order(10024), "Order 10024 cannot be cancelled: it is already cancelled.")

    def test_unknown_order(self):
        fake = self.person(True)
        self.assertEqual(cancel_order(99999), "No order 99999.")
        self.assertEqual(fake.questions, [])

    def test_everything_is_logged(self):
        self.person(True)
        cancel_order(11198)
        cancel_order(10422)
        cancel_order(99999)
        text = self.log_text()
        self.assertIn("asked: Cancel order 11198", text)
        self.assertEqual(text.count("cancel_order 11198"), 1, "one log line for the outcome of order 11198")
        self.assertIn("cancel_order 10422", text, "a refusal is logged too")
        self.assertIn("cancel_order 99999", text, "an unknown order is logged too")

    def test_description_for_the_model(self):
        doc = cancel_order.__doc__ or ""
        self.assertTrue("TODO" not in doc and len(doc.split()) >= 8 and "confirm" in doc.lower(),
                        "write one full sentence: what the tool does, and that a person must confirm it")

    def test_the_agent_asks_the_person_first(self):
        fake = self.person(False)
        answer = run_agent("Can you cancel order 11198?", [order_status, cancel_order])
        self.assertEqual(len(fake.questions), 1, "the agent called the tool, and the tool asked the person")
        self.assertIn("not cancelled", answer)
        self.assertEqual(self.order("11198")["status"], "processing")


class Task3YourTurn(DeskCase):
    def test_yes_moves_the_date(self):
        fake = self.person(True)
        self.assertEqual(change_promised_date(11190, "2026-12-12"), "Order 11190 now has the promised date 2026-12-12.")
        self.assertEqual(self.order("11190")["promised_date"], "2026-12-12")
        self.assertEqual(self.order("11198")["promised_date"], "2026-12-08", "other orders keep their date")
        self.assertIn("2026-12-05", fake.questions[0], "the person sees the old date")
        self.assertIn("2026-12-12", fake.questions[0], "and the new date")

    def test_no_keeps_the_date(self):
        self.person(False)
        self.assertEqual(change_promised_date(11190, "2026-12-12"),
                         "Order 11190 keeps its promised date 2026-12-05. The person said no.")
        self.assertEqual(self.order("11190")["promised_date"], "2026-12-05")

    def test_not_a_date_asks_nobody(self):
        fake = self.person(True)
        self.assertEqual(change_promised_date(11190, "tomorrow"), "'tomorrow' is not a date. Use the form 2026-12-05.")
        self.assertEqual(fake.questions, [])
        self.assertEqual(self.order("11190")["promised_date"], "2026-12-05")

    def test_shipped_and_unknown(self):
        fake = self.person(True)
        self.assertEqual(change_promised_date(10422, "2026-12-12"), "Order 10422 cannot change its date: it is already shipped.")
        self.assertEqual(change_promised_date(99999, "2026-12-12"), "No order 99999.")
        self.assertEqual(fake.questions, [])

    def test_changes_are_logged(self):
        self.person(True)
        change_promised_date(11190, "2026-12-12")
        change_promised_date(10422, "2026-12-12")
        text = self.log_text()
        self.assertIn("change_promised_date 11190", text)
        self.assertIn("change_promised_date 10422", text)

    def test_description_for_the_model(self):
        doc = change_promised_date.__doc__ or ""
        self.assertTrue("TODO" not in doc and len(doc.split()) >= 8 and "confirm" in doc.lower(),
                        "write one full sentence: what the tool does, and that a person must confirm it")

    def test_needs_yes_lists_the_write_tools(self):
        self.assertEqual(sorted(NEEDS_YES), ["cancel_order", "change_promised_date"],
                         "NEEDS_YES holds the names of the tools that change something. order_status only reads, so it is not in it")


if __name__ == "__main__":
    unittest.main()
