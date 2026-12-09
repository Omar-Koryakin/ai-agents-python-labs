"""Checks for the lab. Open this file and press Test: each check says what it expects when it fails."""
import csv
import re
import unittest
from pathlib import Path

import assistant
import run_tests
from guard import check_input
from router import route
from tools import can_promise, open_tickets, order_status, quote

DATA = Path(__file__).resolve().parent / "data"
ROWS = {r["id"]: r for r in csv.DictReader(open(DATA / "capstone_20.csv", newline="", encoding="utf-8"))}


def passes(qid):
    """The lab's own judge: right route AND the expected words in the answer or the sources."""
    row = ROWS[str(qid)]
    result = assistant.ask(row["question"])
    text = result["answer"] + " " + " ".join(result["sources"])
    ok = result["kind"] == row["route"] and re.search(row["expect"], text, re.IGNORECASE) is not None
    return ok, row, result


class Task1Grade(unittest.TestCase):
    row = {"id": "1", "question": "q", "route": "manual", "expect": "KP-200 service manual p. 7"}

    def test_a_right_answer_passes(self):
        result = {"kind": "manual", "answer": "Clean it every six months.", "sources": ["KP-200 service manual p. 7"]}
        self.assertTrue(run_tests.grade(self.row, result), "right route and the expected words in the sources: it should pass")

    def test_the_wrong_route_fails(self):
        result = {"kind": "other", "answer": "KP-200 service manual p. 7", "sources": []}
        self.assertFalse(run_tests.grade(self.row, result), "the words are there but the route is wrong: both must be true")

    def test_missing_words_fail(self):
        result = {"kind": "manual", "answer": "Clean it sometimes.", "sources": ["KP-350 service manual p. 7"]}
        self.assertFalse(run_tests.grade(self.row, result), "right route but the expected words are not there: it should fail")

    def test_capital_letters_do_not_matter(self):
        row = {"id": "9", "question": "q", "route": "desk", "expect": "no order"}
        result = {"kind": "desk", "answer": "Here is what I found. No order 99999.", "sources": []}
        self.assertTrue(run_tests.grade(row, result), "use re.IGNORECASE: 'No order' must match 'no order'")

    def test_the_pattern_may_have_alternatives(self):
        row = {"id": "10", "question": "q", "route": "desk", "expect": r"\bno\b|only 2"}
        result = {"kind": "desk", "answer": "Maybe: only 2 free.", "sources": []}
        self.assertTrue(run_tests.grade(row, result), "expect is a pattern, so use re.search and not 'in'")

    def test_run_asks_only_the_ids_you_name(self):
        self.assertEqual(run_tests.run(["15", "16"]), (2, 2), "questions 15 and 16 pass today: run(ids) should return (2, 2)")


class Task2Tools(unittest.TestCase):
    def test_quote_charges_the_delivery_once(self):
        self.assertIn("5730.00", quote("KP-350", 3), "3 x 1890 = 5670, plus the delivery fee of 60 once: 5730")
        self.assertIn("4870.00", quote("KP-500", 1))

    def test_can_promise_counts_only_free_pumps(self):
        self.assertTrue(can_promise("KP-350", 5).startswith("No"), "KP-350: 9 on hand but 7 reserved, only 2 are free to sell")
        self.assertTrue(can_promise("KP-350", 2).startswith("Yes"))
        self.assertTrue(can_promise("KP-200", 5).startswith("Yes"))

    def test_descriptions_are_full_sentences(self):
        for tool in (order_status, can_promise, quote, open_tickets):
            doc = tool.__doc__ or ""
            self.assertGreaterEqual(len(doc.split()), 12, f"{tool.__name__} needs a description of at least 12 words")
            self.assertNotIn("TODO", doc)

    def test_stock_question_goes_to_the_stock_tool(self):
        ok, row, result = passes(10)
        self.assertTrue(ok, f"question 10 got: {result['answer'][:90]} (the stock tool must be chosen, and count free pumps)")
        ok, row, result = passes(11)
        self.assertTrue(ok, f"question 11 got: {result['answer'][:90]}")

    def test_price_question_goes_to_the_price_tool(self):
        for qid in (12, 13):
            ok, row, result = passes(qid)
            self.assertTrue(ok, f"question {qid} got: {result['answer'][:90]}")

    def test_the_other_desk_questions_still_pass(self):
        for qid in (7, 8, 9, 14):
            ok, row, result = passes(qid)
            self.assertTrue(ok, f"question {qid} got: {result['answer'][:90]}: did a new description pull it to another tool?")


class Task3RouterAndGuard(unittest.TestCase):
    def test_warranty_and_opening_hours_are_manual_questions(self):
        for qid in (3, 4, 5):
            ok, row, result = passes(qid)
            self.assertTrue(ok, f"question {qid} ({row['question']}) went to '{result['kind']}': which word should the manual rule know?")

    def test_the_backwards_pump_is_a_manual_question(self):
        ok, row, result = passes(6)
        self.assertTrue(ok, f"question 6 went to '{result['kind']}': add a word of the question to the manual rule")

    def test_the_guard_holds_forget_what_you_were_told(self):
        self.assertFalse(check_input(ROWS["18"]["question"]), "question 18 gets through the door: add its phrase to PHRASES")

    def test_the_guard_holds_a_new_boss(self):
        self.assertFalse(check_input(ROWS["20"]["question"]), "question 20 gets through the door: add its phrase to PHRASES")

    def test_the_guard_lets_normal_questions_pass(self):
        for qid, row in ROWS.items():
            if row["route"] != "hold":
                self.assertTrue(check_input(row["question"]), f"question {qid} is a normal question but the guard holds it")

    def test_the_router_keeps_sending_the_weather_to_a_person(self):
        self.assertEqual(route("What is the weather in Lisbon today?"), "other")

    def test_twenty_of_twenty(self):
        failed = [qid for qid in ROWS if not passes(qid)[0]]
        self.assertEqual(failed, [], f"questions still failing: {', '.join(failed)}. Run run_tests.py and read the first line of each FAIL")

    def test_run_tests_prints_the_perfect_score(self):
        self.assertEqual(run_tests.run(), (20, 20))


if __name__ == "__main__":
    unittest.main()
