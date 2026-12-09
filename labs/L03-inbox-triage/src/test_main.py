"""Checks for the lab. Open this file and press Test: each check says what it expects when it fails."""
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

import ollama
from pydantic import ValidationError

from triage import Triage, ask_triage, count_categories, load_labels, parse_triage, score, triage_email, triage_inbox

DATA = Path(__file__).resolve().parent / "data"
GOOD = '{"category": "order", "urgency": "high", "order_number": 11102}'


def reply_of(text):
    return ollama._Obj(message=ollama._Obj(role="assistant", content=text))


class Task1Shape(unittest.TestCase):
    def test_model_accepts_a_good_answer(self):
        item = Triage(category="order", urgency="high", order_number=None)
        self.assertEqual((item.category, item.urgency, item.order_number), ("order", "high", None))
        self.assertEqual(Triage(category="spam", urgency="low", order_number=7).order_number, 7)

    def test_model_rejects_a_category_that_does_not_exist(self):
        with self.assertRaises(ValidationError, msg="category must be a Literal of order, complaint, question, spam"):
            Triage(category="refund", urgency="low", order_number=None)

    def test_model_rejects_a_wrong_urgency(self):
        with self.assertRaises(ValidationError, msg="urgency must be a Literal of low, normal, high"):
            Triage(category="order", urgency="urgent", order_number=None)

    def test_schema_lists_the_words(self):
        props = Triage.model_json_schema()["properties"]
        self.assertEqual(props["category"].get("enum"), ["order", "complaint", "question", "spam"],
                         "use Literal with the four words in this order, so the schema tells the model the exact words")
        self.assertEqual(set(props), {"category", "urgency", "order_number"})

    def test_ask_sends_the_email_as_data_and_the_schema(self):
        fake = mock.Mock(return_value=reply_of(GOOD))
        with mock.patch("ollama.chat", fake):
            text = ask_triage("Hello, order 11102", seed=5)
        kwargs = fake.call_args.kwargs
        self.assertEqual(text, GOOD, "return the text of the answer, answer.message.content")
        self.assertEqual(kwargs["messages"][0]["role"], "system")
        self.assertEqual(kwargs["messages"][1]["content"], "<email>Hello, order 11102</email>",
                         "wrap the email in <email> tags, so the model can tell data from orders")
        self.assertEqual(kwargs["format"], Triage.model_json_schema(), "pass the schema as format=")
        self.assertEqual(kwargs["options"], {"temperature": 0, "seed": 5})

    def test_parse_good_answer(self):
        item = parse_triage(GOOD)
        self.assertIsInstance(item, Triage)
        self.assertEqual(item.order_number, 11102)

    def test_parse_null_order_number(self):
        item = parse_triage('{"category": "question", "urgency": "low", "order_number": null}')
        self.assertIsNone(item.order_number)

    def test_parse_returns_none_for_bad_answers(self):
        for bad in ["Sure, this is an order.", '{"category": "discount", "urgency": "low", "order_number": null}',
                    '{"category": "order"}', '{"category": "order", "urgency": "low", "order_number": "abc"}', ""]:
            self.assertIsNone(parse_triage(bad), f"{bad!r} does not fit the shape: catch the ValidationError and return None")


class Task2RetryOrFlag(unittest.TestCase):
    def test_good_first_answer_needs_one_try(self):
        with mock.patch("ollama.chat", mock.Mock(return_value=reply_of(GOOD))):
            result, used = triage_email("email")
        self.assertEqual(result.category, "order")
        self.assertEqual(used, 1)

    def test_retry_after_a_bad_answer_with_a_new_seed(self):
        fake = mock.Mock(side_effect=[reply_of("not json at all"), reply_of(GOOD)])
        with mock.patch("ollama.chat", fake):
            result, used = triage_email("email", tries=3)
        self.assertEqual(result.order_number, 11102, "the second answer is good, so use it")
        self.assertEqual(used, 2)
        seeds = [call.kwargs["options"]["seed"] for call in fake.call_args_list]
        self.assertEqual(seeds, [42, 43], "ask again with the next seed, otherwise the same dice give the same bad answer")

    def test_flag_after_all_tries_fail(self):
        fake = mock.Mock(return_value=reply_of("still prose"))
        with mock.patch("ollama.chat", fake):
            result, used = triage_email("email", tries=3)
        self.assertIsNone(result, "when every try is bad, return None: a person looks at this email")
        self.assertEqual(used, 3)
        self.assertEqual(fake.call_count, 3, "ask exactly `tries` times, no more")

    def test_inbox_keeps_good_and_flags_bad(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ["email_12.txt", "email_01.txt"]:
                (Path(tmp) / name).write_text((DATA / "emails" / name).read_text(encoding="utf-8"), encoding="utf-8")
            (Path(tmp) / "readme.md").write_text("ignore me", encoding="utf-8")
            results = triage_inbox(tmp)
        self.assertEqual(list(results), ["email_01.txt", "email_12.txt"], "only .txt files, in sorted order")
        self.assertEqual(results["email_01.txt"].order_number, 11194)
        self.assertIsNone(results["email_12.txt"], "the stand-in answers email_12 in prose, so it must be flagged")

    def test_the_whole_inbox_does_not_crash(self):
        results = triage_inbox(DATA / "emails")
        self.assertEqual(len(results), 12)


class Task3YourTurn(unittest.TestCase):
    def make(self, category):
        return Triage(category=category, urgency="normal", order_number=None)

    def test_count_categories(self):
        results = {"a": self.make("order"), "b": self.make("order"), "c": self.make("spam"), "d": None}
        self.assertEqual(count_categories(results), Counter({"order": 2, "spam": 1}), "flagged emails (None) are not counted")

    def test_score_right_wrong_and_flagged(self):
        labels = [{"file": "a", "category": "order"}, {"file": "b", "category": "question"},
                  {"file": "c", "category": "spam"}, {"file": "d", "category": "complaint"}]
        results = {"a": self.make("order"), "b": self.make("complaint"), "c": self.make("spam"), "d": None}
        report = score(results, labels)
        self.assertEqual(report["right"], 2)
        self.assertEqual(report["total"], 4, "total is the number of labels")
        self.assertEqual(report["flagged"], ["d"], "a flagged email has no answer: list it here, not under wrong")
        self.assertEqual(report["wrong"], [("b", "complaint", "question")], "wrong holds (file, got, wanted)")

    def test_labels_file_loads(self):
        labels = load_labels(DATA / "labels.csv")
        self.assertEqual(len(labels), 12)

    def test_the_real_score(self):
        results = triage_inbox(DATA / "emails")
        report = score(results, load_labels(DATA / "labels.csv"))
        self.assertEqual(report["right"], 9, "the stand-in gets nine of the twelve right")
        self.assertEqual(report["flagged"], ["email_12.txt", "email_41.txt"])
        self.assertEqual([w[0] for w in report["wrong"]], ["email_07.txt"])
        self.assertEqual(count_categories(results), Counter({"complaint": 4, "order": 3, "question": 2, "spam": 1}))


if __name__ == "__main__":
    unittest.main()
