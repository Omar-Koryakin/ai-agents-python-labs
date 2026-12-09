"""Checks for the lab. Open this file and press Test: each check says what it expects when it fails."""
import tempfile
import unittest
from importlib.metadata import version
from pathlib import Path

from check_setup import check_python, check_package, run_checks, verdict, check_folder, check_csv

DATA = Path(__file__).resolve().parent / "data"


class Task1Checks(unittest.TestCase):
    def test_python_new_enough(self):
        ok, line, fix = check_python((3, 10), current=(3, 13, 1))
        self.assertTrue(ok, "Python 3.13.1 is newer than 3.10, so the check should pass")
        self.assertEqual(line, "OK      Python 3.13.1")
        self.assertEqual(fix, "", "a check that passed has no fix: return an empty string")

    def test_python_too_old(self):
        ok, line, fix = check_python((3, 10), current=(3, 8, 0))
        self.assertFalse(ok, "Python 3.8.0 is older than 3.10, so the check should fail")
        self.assertEqual(line, "MISSING Python 3.8.0")
        self.assertEqual(fix, "install Python 3.10 or newer")

    def test_python_compares_numbers_not_text(self):
        ok, _, _ = check_python((3, 9), current=(3, 10, 0))
        self.assertTrue(ok, "3.10 is newer than 3.9: compare the tuples, not the words, because '10' < '9' as text")

    def test_python_without_current_uses_this_python(self):
        ok, line, _ = check_python((3, 0))
        self.assertTrue(ok)
        self.assertTrue(line.startswith("OK      Python 3."), f"the line should start with OK and the real version, got {line!r}")

    def test_package_installed(self):
        ok, line, fix = check_package("pydantic")
        self.assertTrue(ok, "pydantic is installed in this workspace, so the check should pass")
        self.assertEqual(line, f"OK      pydantic {version('pydantic')}", "the line shows the name and the real version")
        self.assertEqual(fix, "")

    def test_package_missing(self):
        ok, line, fix = check_package("kestrel_no_such_package")
        self.assertFalse(ok, "catch PackageNotFoundError and return False instead of letting it crash the script")
        self.assertEqual(line, "MISSING kestrel_no_such_package")
        self.assertEqual(fix, "pip install kestrel_no_such_package")


class Task2Verdict(unittest.TestCase):
    def test_collects_every_problem_not_only_the_first(self):
        checks = [lambda: (False, "MISSING a", "fix a"), lambda: (True, "OK      b", ""), lambda: (False, "MISSING c", "fix c")]
        lines, problems = run_checks(checks)
        self.assertEqual(lines, ["MISSING a", "OK      b", "MISSING c"], "lines holds the line of every check, in order")
        self.assertEqual(problems, ["fix a", "fix c"], "problems holds the fix of every failed check, and only those")

    def test_all_good_gives_no_problems(self):
        lines, problems = run_checks([lambda: (True, "OK      a", "")])
        self.assertEqual(problems, [])
        self.assertEqual(lines, ["OK      a"])

    def test_verdict_pass(self):
        self.assertEqual(verdict([]), "All checks passed.")

    def test_verdict_lists_the_fixes(self):
        text = verdict(["pip install nothing", "create the folder data"])
        self.assertEqual(text, "Fix these first:\n - pip install nothing\n - create the folder data")

    def test_works_with_the_real_checks(self):
        lines, problems = run_checks([lambda: check_python((99, 0)), lambda: check_package("pydantic")])
        self.assertEqual(problems, ["install Python 99.0 or newer"])
        self.assertEqual(len(lines), 2)


class Task3DataFiles(unittest.TestCase):
    def test_folder_exists(self):
        ok, line, fix = check_folder(DATA)
        self.assertTrue(ok, "the data folder is next to this file, so it exists")
        self.assertEqual(line, "OK      folder data")
        self.assertEqual(fix, "")

    def test_folder_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            ok, line, fix = check_folder(Path(tmp) / "drafts")
            self.assertFalse(ok)
            self.assertEqual(line, "MISSING folder drafts")
            self.assertEqual(fix, "create the folder drafts", "name the folder with Path(path).name")

    def test_csv_ok_counts_rows(self):
        ok, line, fix = check_csv(DATA / "stock.csv", ["model", "on_hand", "reserved"])
        self.assertTrue(ok)
        self.assertEqual(line, "OK      stock.csv has 3 rows", "count the rows below the header")
        self.assertEqual(fix, "")

    def test_csv_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            ok, line, fix = check_csv(Path(tmp) / "orders.csv", ["order_id"])
            self.assertFalse(ok, "a file that does not exist must fail the check, not crash it")
            self.assertEqual(line, "MISSING orders.csv")
            self.assertEqual(fix, "copy orders.csv into the data folder")

    def test_csv_missing_column(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "orders.csv"
            path.write_text("order_id,model\n10001,KP-200\n", encoding="utf-8")
            ok, line, fix = check_csv(path, ["order_id", "qty", "status"])
            self.assertFalse(ok)
            self.assertEqual(line, "MISSING column qty in orders.csv", "name the first missing column only")
            self.assertEqual(fix, "add the column qty to orders.csv")

    def test_csv_header_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "prices.csv"
            path.write_text("model,list_price\n", encoding="utf-8")
            ok, line, fix = check_csv(path, ["model", "list_price"])
            self.assertFalse(ok, "a file with a header and no rows has nothing to work with")
            self.assertEqual(line, "MISSING rows in prices.csv")
            self.assertEqual(fix, "prices.csv has no rows: copy it again")

    def test_the_real_data_files_pass(self):
        lines, problems = run_checks([
            lambda: check_csv(DATA / "orders.csv", ["order_id", "order_date", "company", "model", "qty", "unit_price", "status"]),
            lambda: check_csv(DATA / "customers.csv", ["customer_id", "name", "company", "email"]),
        ])
        self.assertEqual(problems, [], "the Kestrel data files in src/data should pass every check")
        self.assertEqual(lines[0], "OK      orders.csv has 1200 rows")


if __name__ == "__main__":
    unittest.main()
