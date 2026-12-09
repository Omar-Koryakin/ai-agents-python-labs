"""Checks for the lab. Open this file and press Test: each check says what it expects when it fails."""
import unittest
from unittest import mock

import ollama
from ask import ask, ask_safely, build_prompt, cited_numbers, grade, REFUSAL
from search import search
from store import load_question_set

HOT = "How hot can the water be for the KP-350?"
REFUND = "How many days does it take to pay a refund?"
PIZZA = "What is the best pizza restaurant near the office?"


class Task1Prompt(unittest.TestCase):
    def setUp(self):
        self.hits = search(HOT, k=3)
        self.messages = build_prompt(HOT, self.hits)

    def test_a_system_message_then_a_user_message(self):
        self.assertEqual([m["role"] for m in self.messages], ["system", "user"])

    def test_the_rules(self):
        rules = self.messages[0]["content"]
        self.assertIn("only", rules.lower(), "tell the model to use only the excerpts")
        self.assertIn("I do not know", rules, "tell the model what to say when the excerpts do not answer")
        self.assertIn("[1]", rules, "show the model how to cite, for example [1]")

    def test_the_excerpts_are_numbered_in_order_with_their_page(self):
        text = self.messages[1]["content"]
        for number, hit in enumerate(self.hits, 1):
            self.assertIn(f"[{number}] {hit['doc']} p. {hit['page']}: {hit['text']}", text,
                          f"excerpt {number} should read: [{number}] document p. page: text")
        self.assertLess(text.index("[1]"), text.index("[2]"))
        self.assertLess(text.index("[2]"), text.index("[3]"))

    def test_the_question_comes_last(self):
        text = self.messages[1]["content"]
        self.assertTrue(text.rstrip().endswith("Question: " + HOT), "end the user message with: Question: and the question")


class Task2Ask(unittest.TestCase):
    def test_cited_numbers(self):
        self.assertEqual(cited_numbers("It is 60 degrees [1] and the pump stops [3]."), [1, 3])

    def test_cited_numbers_ignore_repeats_and_other_brackets(self):
        self.assertEqual(cited_numbers("Fact [2]. Same fact [2]. Another [1]. A note (see [x])."), [2, 1])

    def test_no_numbers_when_nothing_is_cited(self):
        self.assertEqual(cited_numbers("I do not know."), [])

    def test_ask_returns_the_answer_and_the_sources_it_sent(self):
        result = ask(HOT)
        self.assertIn("60 degrees", result["answer"])
        self.assertEqual(len(result["sources"]), 3)
        self.assertEqual(result["sources"], search(HOT, k=3), "sources are the hits that were sent, best first")

    def test_the_model_gets_the_prompt_of_task_1(self):
        with mock.patch("ollama.chat", wraps=ollama.chat) as chat:
            ask(REFUND)
        chat.assert_called_once()
        self.assertEqual(chat.call_args.kwargs["messages"], build_prompt(REFUND, search(REFUND, k=3)))
        self.assertIs(chat.call_args.kwargs["think"], False)

    def test_the_cited_number_points_at_the_right_source(self):
        result = ask(REFUND)
        numbers = cited_numbers(result["answer"])
        self.assertEqual(numbers, [2], "the practice answer quotes the second source")
        self.assertIn("14 days", result["sources"][numbers[0] - 1]["text"],
                      "source number n is sources[n - 1]: lists count from 0, the labels from 1")


class Task3Grade(unittest.TestCase):
    def test_a_question_the_manuals_cannot_answer_is_refused_without_the_model(self):
        with mock.patch("ollama.chat") as chat:
            result = ask_safely(PIZZA)
        chat.assert_not_called()
        self.assertEqual(result, {"answer": REFUSAL, "sources": []})
        self.assertIn("I do not know", REFUSAL)

    def test_a_good_question_is_answered(self):
        result = ask_safely(HOT)
        self.assertIn("[1]", result["answer"])
        self.assertEqual(len(result["sources"]), 3)

    def test_the_whole_set_is_graded(self):
        score = grade(load_question_set())
        self.assertEqual(score["total"], 9)
        self.assertEqual(score["misses"], [], "every answer should cite a real source from the right page")
        self.assertEqual(score["right"], 9)

    def test_a_citation_of_a_source_that_was_not_sent_is_wrong(self):
        fake = {"answer": "It is 60 degrees [7].", "sources": search(HOT, k=3)}
        item = [{"question": HOT, "doc": "KP-350_service_manual.pdf", "page": 2}]
        with mock.patch("ask.ask_safely", return_value=fake):
            self.assertEqual(grade(item), {"right": 0, "total": 1, "misses": [HOT]})

    def test_an_answer_without_a_citation_is_wrong(self):
        fake = {"answer": "It is 60 degrees.", "sources": search(HOT, k=3)}
        item = [{"question": HOT, "doc": "KP-350_service_manual.pdf", "page": 2}]
        with mock.patch("ask.ask_safely", return_value=fake):
            self.assertEqual(grade(item)["right"], 0)

    def test_a_citation_of_the_wrong_page_is_wrong(self):
        fake = {"answer": "It is 60 degrees [2].", "sources": search(HOT, k=3)}      # source 2 is page 1
        item = [{"question": HOT, "doc": "KP-350_service_manual.pdf", "page": 2}]
        with mock.patch("ask.ask_safely", return_value=fake):
            self.assertEqual(grade(item)["right"], 0)


if __name__ == "__main__":
    unittest.main()
