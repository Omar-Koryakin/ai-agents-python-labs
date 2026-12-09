"""Checks for the lab. Open this file and press Test: each check says what it expects when it fails."""
import unittest
from unittest import mock

import ollama
from agent import run_agent
from tools import order_status, stock_level, price_of, last_order


class Task1Tools(unittest.TestCase):
    def test_stock_level_counts_free_pumps(self):
        self.assertEqual(stock_level("KP-200"), "KP-200: 46 on hand, 12 reserved, 34 free to sell.")
        self.assertEqual(stock_level("KP-500"), "KP-500: 3 on hand, 3 reserved, 0 free to sell.")

    def test_stock_level_unknown_model(self):
        self.assertEqual(stock_level("KP-999"), "No model KP-999.")

    def test_price_of_gives_price_fee_and_lead_time(self):
        text = price_of("KP-350")
        for part in ("1890.00", "60.00", "3 days", "14 days"):
            self.assertIn(part, text, f"price_of('KP-350') should mention {part}")

    def test_every_tool_has_a_description(self):
        for tool in (stock_level, price_of):
            self.assertTrue(tool.__doc__ and "TODO" not in tool.__doc__ and len(tool.__doc__.split()) >= 8,
                            f"{tool.__name__} needs a docstring of one full sentence: the model reads only that")


class Task2Loop(unittest.TestCase):
    tools = [order_status, stock_level, price_of]

    def test_answers_a_stock_question_with_the_tool(self):
        answer = run_agent("How many KP-500 pumps are free to sell today?", self.tools)
        self.assertIn("0 free to sell", answer)

    def test_answers_an_order_question(self):
        answer = run_agent("Is order 10422 shipped, and when was it promised?", self.tools)
        self.assertIn("status shipped", answer)
        self.assertIn("2026-11-20", answer)

    def test_a_tool_error_does_not_crash_the_agent(self):
        def broken_tool(model: str) -> str:
            """Return the stock of one pump model, free to sell, on hand."""
            raise RuntimeError("the stock file is locked")
        answer = run_agent("How many KP-200 pumps are free to sell?", [broken_tool])
        self.assertIn("Error", answer, "catch the error and send it back to the model as the tool result")

    def test_stops_after_max_steps(self):
        endless = mock.Mock(return_value=ollama._Obj(message=ollama._Obj(
            role="assistant", content="", tool_calls=[ollama._Obj(function=ollama._Obj(name="stock_level", arguments={"model": "KP-200"}))])))
        with mock.patch("ollama.chat", endless):
            answer = run_agent("Keep checking the stock", self.tools, max_steps=3)
        self.assertEqual(answer, "Stopped: too many steps.")
        self.assertEqual(endless.call_count, 3, "the loop should ask the model exactly max_steps times")


class Task3YourTool(unittest.TestCase):
    def test_last_order_of_a_company(self):
        text = last_order("Rahman Building Services")
        self.assertIn("11198", text)
        self.assertIn("processing", text)

    def test_last_order_unknown_company(self):
        self.assertEqual(last_order("Nobody Ltd"), "No orders for Nobody Ltd.")

    def test_the_agent_uses_it(self):
        answer = run_agent("What is the last order of Rahman Building Services?",
                           [order_status, stock_level, price_of, last_order])
        self.assertIn("11198", answer)


if __name__ == "__main__":
    unittest.main()
