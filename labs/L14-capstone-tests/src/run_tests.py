"""The test set: asks the twenty questions of data/capstone_20.csv and prints the failures and the score.
Run it on its own (press Run), or only some questions: the ids go after the file name, for example  run_tests.py 11 12"""
import csv
import re
import sys
from pathlib import Path

from assistant import ask

DATA = Path(__file__).resolve().parent / "data"


def load_rows(ids=None):
    with open(DATA / "capstone_20.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return [row for row in rows if not ids or row["id"] in ids]


# Task 1: write grade. A question passes when BOTH are true:
#   - the route that came back (result["kind"]) is the route of the row, and
#   - the pattern row["expect"] is found (re.search, capital letters ignored) in the answer and the sources together.
# result is what ask() returns: {"kind": "...", "answer": "...", "sources": ["..."]}. Return True or False.
def grade(row, result):
    raise NotImplementedError("Task 1: write grade")


def run(ids=None):
    """Ask the questions, print every failure, print the score, and return (passed, asked)."""
    rows = load_rows(ids)
    passed = 0
    for row in rows:
        result = ask(row["question"])
        if grade(row, result):
            passed += 1
        else:
            print("FAIL", row["id"], row["question"])
            print("     got", result["kind"], "| answer:", result["answer"][:80])
    print(passed, "of", len(rows), "passed")
    return passed, len(rows)


if __name__ == "__main__":
    run(sys.argv[1:])
