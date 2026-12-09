"""Checks for the lab. Open this file and press Test: each check says what it expects when it fails."""
import unittest

import agent
import check
import tools


class Task1Tools(unittest.TestCase):
    def test_count_tickets(self):
        self.assertEqual(tools.count_tickets("open"), "6 tickets have status open.")
        self.assertEqual(tools.count_tickets("closed"), "314 tickets have status closed.")

    def test_hours_total_has_one_decimal(self):
        self.assertEqual(tools.hours_total("KP-350"), "KP-350 tickets took 234.5 hours in total.",
                         "add the column hours as float numbers and print the sum with one decimal")
        self.assertEqual(tools.hours_total("KP-500"), "KP-500 tickets took 89.0 hours in total.")

    def test_descriptions_are_full_sentences(self):
        for tool in (tools.count_tickets, tools.hours_total):
            doc = tool.__doc__ or ""
            self.assertTrue("TODO" not in doc and len(doc.split()) >= 8,
                            f"{tool.__name__} needs a description of one full sentence: the model reads only that")

    def test_the_agent_picks_the_count_tool(self):
        answer, results = agent.ask('How many tickets have the status "open"?')
        self.assertIn("6 tickets have status open", answer, f"the agent answered: {answer[:100]}")
        self.assertEqual(len(results), 1)

    def test_the_agent_picks_the_hours_tool(self):
        answer, results = agent.ask("How many hours did the tickets of the KP-350 take?")
        self.assertIn("234.5 hours", answer, f"the agent answered: {answer[:100]}")


class Task2Check(unittest.TestCase):
    def test_numbers_of_a_text(self):
        self.assertEqual(check.numbers("6 tickets have status open."), {"6"})
        self.assertEqual(check.numbers("KP-350 tickets took 234.5 hours in total."), {"234.5"},
                         "KP-350 is a name, not a number: keep only words that are numbers")

    def test_commas_dollar_signs_and_brackets(self):
        self.assertEqual(check.numbers("That is $3,931,140.00 from 12 orders (T0310)."), {"3931140.00", "12"})
        self.assertEqual(check.numbers("Top 3 issues: low pressure (56), leak (48)."), {"3", "56", "48"})

    def test_a_verified_answer(self):
        results = ["6 tickets have status open."]
        self.assertEqual(check.unverified("There are 6 open tickets.", results), [])

    def test_a_number_the_model_added_itself(self):
        results = ["KP-200 tickets took 500.0 hours in total.", "KP-350 tickets took 234.5 hours in total."]
        self.assertEqual(check.unverified("Together they took 734.5 hours: 500.0 and 234.5.", results), ["734.5"],
                         "734.5 is true, but no tool returned it, so it is unverified")

    def test_unverified_is_sorted(self):
        self.assertEqual(check.unverified("1 2 3 10", ["2"]), ["1", "10", "3"], "return sorted(...) of the difference of the two sets")

    def test_the_agents_answers_pass_the_check(self):
        answer, results = agent.ask('How many tickets have the status "closed"?')
        self.assertEqual(check.unverified(answer, results), [], f"answer: {answer[:100]}; results: {results}")


class Task3YourTools(unittest.TestCase):
    def test_top_issues(self):
        self.assertEqual(tools.top_issues(3), "Top 3 issues: low pressure (56), leak (48), maintenance (47).")
        self.assertTrue(tools.top_issues(1).startswith("Top 1 issues: low pressure (56)"))

    def test_total_hours(self):
        self.assertEqual(tools.total_hours(), "All tickets took 823.5 hours in total.")

    def test_the_new_descriptions(self):
        for tool in (tools.top_issues, tools.total_hours):
            doc = tool.__doc__ or ""
            self.assertTrue("TODO" not in doc and len(doc.split()) >= 8, f"{tool.__name__} needs a description of one full sentence")

    def test_the_agent_answers_the_top_list(self):
        answer, results = agent.ask("Which 3 issues come up most often?")
        self.assertIn("low pressure (56)", answer, f"the agent answered: {answer[:100]}")
        self.assertEqual(check.unverified(answer, results), [])

    def test_the_agent_answers_the_total(self):
        answer, results = agent.ask("How many hours did all tickets take in total?")
        self.assertIn("823.5", answer, f"the agent answered: {answer[:100]}: is total_hours chosen over hours_total?")
        self.assertEqual(check.unverified(answer, results), [])


if __name__ == "__main__":
    unittest.main()
