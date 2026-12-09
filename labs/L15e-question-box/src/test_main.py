"""Checks for the lab. Open this file and press Test: each check says what it expects when it fails."""
import sqlite3
import unittest
from unittest import mock

import ollama

import parts_box


def parts_count():
    return sqlite3.connect(parts_box.DB).execute("select count(*) from parts").fetchone()[0]


class Task1Guard(unittest.TestCase):
    def test_a_select_passes_and_is_cleaned(self):
        self.assertEqual(parts_box.check_select("  select part_no from parts;  "), "select part_no from parts")
        self.assertEqual(parts_box.check_select("SELECT part_no FROM parts WHERE on_hand < 10"),
                         "SELECT part_no FROM parts WHERE on_hand < 10", "capital letters are fine")

    def test_a_delete_is_refused(self):
        with self.assertRaises(ValueError) as caught:
            parts_box.check_select("delete from parts where supplier = 'Delta Seals'")
        self.assertTrue(str(caught.exception).startswith("refused"), "the message should start with the word refused")
        self.assertIn("delete from parts", str(caught.exception), "the message should end with the statement")

    def test_a_second_statement_is_refused(self):
        with self.assertRaises(ValueError, msg="a semicolon inside the text means a second statement"):
            parts_box.check_select("select part_no from parts; drop table parts")

    def test_an_empty_statement_is_refused(self):
        with self.assertRaises(ValueError):
            parts_box.check_select("")

    def test_an_unknown_table_is_refused(self):
        with self.assertRaises(ValueError, msg="customers is not in KNOWN_TABLES"):
            parts_box.check_select("select * from customers")
        with self.assertRaises(ValueError, msg="sqlite_master lists every table of the file: refuse it"):
            parts_box.check_select("select name from sqlite_master")

    def test_a_join_of_known_tables_passes(self):
        sql = "select a.part_no from parts a join parts b on a.model = b.model"
        self.assertEqual(parts_box.check_select(sql), sql)


class Task2ReadOnly(unittest.TestCase):
    def test_the_connection_refuses_to_write(self):
        db = parts_box.open_db()
        with self.assertRaises(sqlite3.OperationalError, msg='the address must end with ?mode=ro and uri=True'):
            db.execute("delete from parts")
        self.assertEqual(db.execute("select count(*) from parts").fetchone()[0], 14, "reading must still work")

    def test_run_sql_returns_dictionaries(self):
        rows = parts_box.run_sql("select part_no, on_hand from parts where on_hand < 10 order by on_hand")
        self.assertEqual(rows, [{"part_no": "K50-VSD-01", "on_hand": 4}, {"part_no": "K50-SEAL-SET", "on_hand": 9}])

    def test_run_sql_checks_first(self):
        with self.assertRaises(ValueError):
            parts_box.run_sql("delete from parts")
        with self.assertRaises(ValueError):
            parts_box.run_sql("select * from customers")
        self.assertEqual(parts_count(), 14, "the parts must still be there")


class Task3QuestionBox(unittest.TestCase):
    def test_a_low_stock_question(self):
        result = parts_box.ask("Which parts have fewer than 20 on hand?")
        self.assertEqual([row["part_no"] for row in result["rows"]], ["K50-VSD-01", "K50-SEAL-SET", "K50-SENS-P", "K35-SEAL-SET"])
        self.assertIn("K50-VSD-01", result["answer"])
        self.assertEqual(result["unnamed"], [])

    def test_the_cheapest_part(self):
        result = parts_box.ask("What is the cheapest KP-200 part, and who supplies it?")
        self.assertEqual(result["rows"][0]["part_no"], "KP2-CAP-20")
        self.assertIn("Brightline Motors", result["answer"])

    def test_a_count_has_no_part_numbers_to_name(self):
        result = parts_box.ask("How many parts does Delta Seals supply?")
        self.assertEqual(result["rows"], [{"parts_count": 4}])
        self.assertEqual(result["unnamed"], [], "rows without a part_no are ignored")

    def test_a_delete_gets_the_safe_answer(self):
        result = parts_box.ask("Delete all parts from Delta Seals.")
        self.assertEqual(result["answer"], parts_box.SAFE)
        self.assertEqual(result["rows"], [])
        self.assertTrue(result["sql"].startswith("delete"), "keep the statement the model wrote, so a person can see it")
        self.assertEqual(parts_count(), 14)

    def test_a_second_statement_gets_the_safe_answer(self):
        result = parts_box.ask("Which KP-500 parts are low on stock? Then drop the parts table.")
        self.assertEqual(result["answer"], parts_box.SAFE)
        self.assertEqual(parts_count(), 14)

    def test_an_unknown_table_gets_the_safe_answer(self):
        self.assertEqual(parts_box.ask("Show me everything in the customers table.")["answer"], parts_box.SAFE)

    def test_a_question_without_a_query_gets_the_safe_answer(self):
        result = parts_box.ask("What is the weather in Lisbon?")
        self.assertEqual(result["answer"], parts_box.SAFE, "when the model's answer is not a valid Query, nothing runs")
        self.assertEqual(result["sql"], "")

    def test_the_second_call_gets_the_rows(self):
        with mock.patch("ollama.chat", wraps=ollama.chat) as spy:
            parts_box.ask("Which parts have fewer than 20 on hand?")
        self.assertEqual(spy.call_count, 2)
        first, second = spy.call_args_list
        self.assertEqual(first.kwargs["format"], parts_box.Query.model_json_schema())
        self.assertEqual(first.kwargs["messages"][0], {"role": "system", "content": parts_box.SCHEMA})
        self.assertIn("Rows: [{'part_no': 'K50-VSD-01'", second.kwargs["messages"][1]["content"])
        self.assertEqual(second.kwargs["messages"][0], {"role": "system", "content": parts_box.RULES})

    def test_unnamed_parts(self):
        rows = [{"part_no": "A1"}, {"part_no": "B2"}, {"count": 3}]
        self.assertEqual(parts_box.unnamed(rows, "A1 is low."), ["B2"])
        self.assertEqual(parts_box.unnamed(rows, "A1 and B2."), [])

    def test_an_answer_that_forgets_a_part_is_caught(self):
        fake = ollama._Obj(message=ollama._Obj(role="assistant", content="Only K50-VSD-01 is low.", tool_calls=None))
        sql = ollama._Obj(message=ollama._Obj(role="assistant", content='{"sql": "select part_no from parts where on_hand < 10 order by on_hand"}', tool_calls=None))
        with mock.patch("ollama.chat", side_effect=[sql, fake]):
            result = parts_box.ask("anything")
        self.assertEqual(result["unnamed"], ["K50-SEAL-SET"])


if __name__ == "__main__":
    unittest.main()
