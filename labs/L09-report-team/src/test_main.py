"""Checks for the lab. Open this file and press Test: each check says what it expects when it fails."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import team
from team import (approved, reviewer, run_boss, run_team, save_report, supervisor, week_facts, week_range, writer)

FACTS_46 = ("Week 46: 27 orders, $95,810 in sales. Week 45: 27 orders, $77,240 in sales. "
            "Orders by model in week 46: KP-200 14, KP-350 10, KP-500 3. "
            "Support tickets opened in week 46: 7, still open: 4.")


class Recorder:
    """Stands in for ask: remembers what each agent sent and gives a fixed answer."""

    def __init__(self, answer="OK"):
        self.answer = answer
        self.calls = []

    def __call__(self, rules, text, think=False):
        self.calls.append((rules, text))
        return self.answer


class Task1DataWorker(unittest.TestCase):
    def test_week_range(self):
        self.assertEqual(week_range(46), ("2026-11-09", "2026-11-15"), "Monday to Sunday of week 46")
        self.assertEqual(week_range(45), ("2026-11-02", "2026-11-08"))

    def test_week_facts_week_46(self):
        self.assertEqual(week_facts(46), FACTS_46, "the numbers come from the files, in exactly this shape")

    def test_week_facts_week_47(self):
        self.assertEqual(week_facts(47),
                         "Week 47: 26 orders, $86,920 in sales. Week 46: 27 orders, $95,810 in sales. "
                         "Orders by model in week 47: KP-200 12, KP-350 13, KP-500 1. "
                         "Support tickets opened in week 47: 4, still open: 2.")

    def test_the_data_worker_makes_no_model_call(self):
        with mock.patch("ollama.chat", side_effect=AssertionError("the data worker must not call the model")):
            week_facts(46)


class Task2WriterReviewer(unittest.TestCase):
    def test_writer_first_try(self):
        fake = Recorder("A report.")
        with mock.patch.object(team, "ask", fake):
            self.assertEqual(writer("some facts"), "A report.")
        rules, text = fake.calls[0]
        self.assertEqual(rules, team.WRITER)
        self.assertEqual(text, "Facts: some facts", "the first try gets the facts and nothing else")

    def test_writer_second_try_gets_draft_and_notes(self):
        fake = Recorder("A better report.")
        with mock.patch.object(team, "ask", fake):
            writer("some facts", "old draft", "NOTES: add the tickets")
        text = fake.calls[0][1]
        self.assertTrue(text.startswith("Facts: some facts"))
        self.assertIn("Your last report:\nold draft", text, "the writer must see its own last report")
        self.assertIn("Reviewer notes: NOTES: add the tickets", text, "and the reviewer's notes")
        self.assertTrue(text.endswith("Write the report again and fix the notes."))

    def test_reviewer_sees_facts_and_report(self):
        fake = Recorder("APPROVED")
        with mock.patch.object(team, "ask", fake):
            self.assertEqual(reviewer("some facts", "the report"), "APPROVED")
        rules, text = fake.calls[0]
        self.assertEqual(rules, team.REVIEWER)
        self.assertEqual(text, "Facts: some facts\n\nReport to check: the report")

    def test_approved_reads_the_first_word(self):
        self.assertTrue(approved("APPROVED"))
        self.assertTrue(approved("  approved.  "), "any capitals, and spaces around it, are fine")
        self.assertFalse(approved("NOTES: please add the tickets"))
        self.assertFalse(approved("NOTES: not APPROVED yet"), "look at how the answer STARTS, not at where the word appears")

    def test_team_stops_when_approved(self):
        drafts = []

        def fake_writer(facts, draft="", notes=""):
            drafts.append((draft, notes))
            return "report %d" % len(drafts)

        with mock.patch.object(team, "writer", fake_writer), mock.patch.object(team, "reviewer", lambda f, d: "APPROVED"):
            result = run_team("facts")
        self.assertEqual(result, {"draft": "report 1", "notes": "APPROVED", "rounds": 1, "approved": True},
                         "an approval in round one ends the loop at once")
        self.assertEqual(len(drafts), 1)

    def test_team_writer_gets_the_last_draft_and_notes(self):
        seen = []

        def fake_writer(facts, draft="", notes=""):
            seen.append((draft, notes))
            return "report %d" % (len(seen))

        answers = iter(["NOTES: one", "APPROVED"])
        with mock.patch.object(team, "writer", fake_writer), mock.patch.object(team, "reviewer", lambda f, d: next(answers)):
            result = run_team("facts")
        self.assertEqual(seen, [("", ""), ("report 1", "NOTES: one")], "round two gives the writer its last report and the notes")
        self.assertEqual((result["rounds"], result["approved"], result["draft"]), (2, True, "report 2"))

    def test_the_round_limit_stops_a_reviewer_who_never_approves(self):
        calls = []
        with mock.patch.object(team, "writer", lambda f, d="", n="": calls.append("w") or "draft"), \
                mock.patch.object(team, "reviewer", lambda f, d: calls.append("r") or "NOTES: no"):
            result = run_team("facts", max_rounds=3)
        self.assertEqual(calls, ["w", "r", "w", "r", "w", "r"], "three rounds of writer then reviewer, then stop")
        self.assertEqual(result["rounds"], 3)
        self.assertFalse(result["approved"])
        self.assertEqual(result["notes"], "NOTES: no")

    def test_week_46_with_the_stand_in_model(self):
        result = run_team(week_facts(46))
        self.assertTrue(result["approved"], "the stand-in reviewer asks for the open tickets once, then approves")
        self.assertEqual(result["rounds"], 2)
        self.assertIn("four are still open", result["draft"])


class Task3Supervisor(unittest.TestCase):
    def state(self, facts="", report=""):
        return {"task": "Write the report", "facts": facts, "report": report, "result": None}

    def test_supervisor_message_has_three_lines(self):
        fake = Recorder("data")
        with mock.patch.object(team, "ask", fake):
            supervisor(self.state())
            supervisor(self.state("F", "R"))
        self.assertEqual(fake.calls[0][0], team.SUPERVISOR)
        self.assertEqual(fake.calls[0][1], "Task: Write the report\nFacts found: none yet\nReport written: none yet",
                         "an empty part is written as none yet")
        self.assertEqual(fake.calls[1][1], "Task: Write the report\nFacts found: F\nReport written: R")

    def test_supervisor_cleans_the_word(self):
        for said, expected in [("data", "data"), ("  Writer.\n", "writer"), ("DONE", "done"), ("Let me think about it", "unknown"),
                               ("banana", "unknown")]:
            with mock.patch.object(team, "ask", Recorder(said)):
                self.assertEqual(supervisor(self.state()), expected, f"the answer {said!r}")

    def test_boss_follows_the_supervisor(self):
        words = iter(["data", "writer", "done"])
        result = {"draft": "D", "notes": "APPROVED", "rounds": 1, "approved": True}
        with mock.patch.object(team, "supervisor", lambda state: next(words)), \
                mock.patch.object(team, "week_facts", lambda week: "FACTS %d" % week), \
                mock.patch.object(team, "run_team", lambda facts: result):
            state, path = run_boss("task", 46)
        self.assertEqual(path, ["data", "writer", "done"])
        self.assertEqual(state["facts"], "FACTS 46")
        self.assertEqual(state["report"], "D")
        self.assertEqual(state["result"], result)

    def test_unknown_word_stops_the_boss(self):
        with mock.patch.object(team, "supervisor", lambda state: "unknown"):
            state, path = run_boss("task", 46)
        self.assertEqual(path, ["unknown"], "a word that is not a worker ends the run")

    def test_step_limit(self):
        with mock.patch.object(team, "supervisor", lambda state: "data"), mock.patch.object(team, "week_facts", lambda week: "F"):
            state, path = run_boss("task", 46, max_steps=4)
        self.assertEqual(path, ["data"] * 4, "a supervisor that never says done is stopped after max_steps")

    def test_the_whole_team_with_the_stand_in_model(self):
        state, path = run_boss("Write the weekly report for week 46.", 46)
        self.assertEqual(path, ["data", "writer", "done"])
        self.assertIn("27 orders", state["report"])
        self.assertTrue(state["result"]["approved"])

    def test_save_report_approved(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = save_report(Path(tmp) / "reports", 46, {"draft": "Sales went up.", "notes": "APPROVED", "rounds": 2, "approved": True})
            self.assertEqual(path.name, "week_46.md")
            self.assertEqual(path.read_text(encoding="utf-8"),
                             "# Weekly report, week 46\n\nSales went up.\n\nReviewer: approved after 2 rounds.\n")

    def test_save_report_not_approved(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = save_report(tmp, 47, {"draft": "Sales went down.", "notes": "NOTES: why", "rounds": 2, "approved": False})
            self.assertEqual(path.read_text(encoding="utf-8"),
                             "# Weekly report, week 47\n\nSales went down.\n\nReviewer: NOT approved after 2 rounds. "
                             "A person must read this report before it is sent.\n",
                             "a report the reviewer never approved says so, so nobody sends it by mistake")


if __name__ == "__main__":
    unittest.main()
