"""Checks for the lab. Open this file and press Test: each check says what it expects when it fails."""
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

import ollama
from pydantic import ValidationError

import actions

HERE = Path(__file__).resolve().parent
NOTES = (HERE / "data" / "meeting_2026-12-01.txt").read_text(encoding="utf-8")
TODAY = date(2026, 12, 1)       # a Tuesday


def need(name, task):
    thing = getattr(actions, name, None)
    if thing is None:
        raise AssertionError(f"actions.py needs a class {name} (Task {task})")
    return thing


class Task1Form(unittest.TestCase):
    def test_action_has_three_text_fields(self):
        self.assertEqual(set(need("Action", 1).model_fields), {"owner", "task", "due_words"})

    def test_actions_holds_a_list(self):
        Action, Actions = need("Action", 1), need("Actions", 1)
        one = Actions(items=[Action(owner="Luis", task="Call", due_words="tomorrow")])
        self.assertEqual(one.items[0].owner, "Luis")

    def test_a_form_with_a_missing_box_is_refused(self):
        with self.assertRaises(ValidationError, msg="Action must need all three fields"):
            need("Action", 1)(owner="Luis", task="Call")

    def test_extract_actions_gives_five_actions(self):
        result = actions.extract_actions(NOTES)
        self.assertIsInstance(result, need("Actions", 1), "return the Actions object, not the text")
        self.assertEqual(len(result.items), 5)
        self.assertEqual(result.items[0].owner, "Luis Ortega")
        self.assertEqual(result.items[0].due_words, "tomorrow")

    def test_the_call_uses_the_form_as_format(self):
        with mock.patch("ollama.chat", wraps=ollama.chat) as spy:
            actions.extract_actions(NOTES)
        kwargs = spy.call_args.kwargs
        self.assertEqual(kwargs.get("format"), need("Actions", 1).model_json_schema(), "pass format=Actions.model_json_schema()")
        messages = kwargs["messages"]
        self.assertIn("exact words", messages[0]["content"], "the system message is RULES: it asks for the exact words of the deadline")
        self.assertEqual(messages[-1]["role"], "user")
        self.assertIn("Maybe later, not now", messages[-1]["content"], "the notes go to the model as the user message")


class Task2Calendar(unittest.TestCase):
    def test_today_and_tomorrow(self):
        self.assertEqual(actions.to_date("today", TODAY), date(2026, 12, 1))
        self.assertEqual(actions.to_date("Tomorrow", TODAY), date(2026, 12, 2))

    def test_a_weekday_name(self):
        self.assertEqual(actions.to_date("by Thursday", TODAY), date(2026, 12, 3), "Thursday after Tuesday 1 December is the 3rd")

    def test_a_weekday_with_a_day_number(self):
        self.assertEqual(actions.to_date("Monday the 7th", TODAY), date(2026, 12, 7))
        self.assertEqual(actions.to_date("Friday the 11th", TODAY), date(2026, 12, 11), "the 11th is a Friday, a week after Friday the 4th")

    def test_no_date_is_none(self):
        self.assertIsNone(actions.to_date("by next week", TODAY), "never guess: return None")
        self.assertIsNone(actions.to_date("", TODAY))

    def test_build_list_keeps_the_dated_actions(self):
        lines, found, skipped = actions.build_list(actions.extract_actions(NOTES), TODAY)
        self.assertEqual(len(lines), 3)
        self.assertIn("- [ ] Luis: Call the three customers who are waiting for KP-350 quotes and tell them the new delivery date (due 2026-12-02)", lines)
        self.assertEqual(found, {("2026-12-02", "Luis"), ("2026-12-07", "Samuel"), ("2026-12-11", "Elena")})

    def test_build_list_prints_nothing_for_the_undated_but_returns_them(self):
        lines, found, skipped = actions.build_list(actions.extract_actions(NOTES), TODAY)
        self.assertEqual(skipped, ["Hana Mori | Ask the accountant which format she prefers for the supplier invoices",
                                   "Samuel Okafor | Inspect the new KP-350 pumps when they arrive"])


class Task3Check(unittest.TestCase):
    expected = {("2026-12-02", "Luis"), ("2026-12-07", "Samuel"), ("2026-12-11", "Elena")}

    def test_nothing_missing_nothing_extra(self):
        self.assertEqual(actions.check(set(self.expected), self.expected), ([], []))

    def test_a_missing_promise(self):
        found = set(self.expected) - {("2026-12-07", "Samuel")}
        self.assertEqual(actions.check(found, self.expected), ([("2026-12-07", "Samuel")], []))

    def test_an_extra_action_and_sorted_lists(self):
        found = set(self.expected) | {("2026-12-09", "Hana"), ("2026-12-03", "Elena")}
        missing, extra = actions.check(found, self.expected)
        self.assertEqual(missing, [])
        self.assertEqual(extra, [("2026-12-03", "Elena"), ("2026-12-09", "Hana")], "return sorted lists, earliest date first")

    def test_the_real_meeting_passes_the_check(self):
        lines, found, skipped = actions.build_list(actions.extract_actions(NOTES), TODAY)
        self.assertEqual(actions.check(found, self.expected), ([], []))

    def test_write_list_writes_the_markdown_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "actions.md"
            actions.write_list(["- [ ] Luis: Call (due 2026-12-02)", "- [ ] Elena: Test (due 2026-12-11)"], path, TODAY)
            self.assertEqual(path.read_text(encoding="utf-8"),
                             "# Actions, meeting of 2026-12-01\n\n- [ ] Luis: Call (due 2026-12-02)\n- [ ] Elena: Test (due 2026-12-11)\n")


if __name__ == "__main__":
    unittest.main()
