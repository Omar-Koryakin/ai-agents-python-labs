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


def grade(row, result):
    text = result["answer"] + " " + " ".join(result["sources"])
    right_route = result["kind"] == row["route"]
    found = re.search(row["expect"], text, re.IGNORECASE) is not None
    return right_route and found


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
