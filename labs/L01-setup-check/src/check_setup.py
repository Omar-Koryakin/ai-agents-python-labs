"""check_setup: one script that tests a PC and prints OK or exactly what to fix. It only reads, it changes nothing.

Every check returns three things: ok (True or False), one line to print, and the fix to suggest when it failed
(an empty string when it passed). A line starts with "OK      " or "MISSING ", like the lines in the lesson.
"""
import csv
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path


# Task 1: two checks.
def check_python(minimum=(3, 10), current=None):
    """Is this Python at least the minimum version? current is for testing; None means the Python running this."""
    # current = tuple(current or sys.version_info[:3])      the running version, as a tuple such as (3, 13, 1)
    # Tuples compare piece by piece, so (3, 13, 1) >= (3, 10) is True.
    # Passed: (True, "OK      Python 3.13.1", "")
    # Too old: (False, "MISSING Python 3.8.0", "install Python 3.10 or newer")   (use the minimum in the fix)
    raise NotImplementedError("Task 1: write check_python")


def check_package(name):
    """Is the package installed? Return the same three things as check_python."""
    # Ask importlib.metadata.version(name). It raises PackageNotFoundError when the package is not installed.
    # Installed:     (True, "OK      pydantic 2.14.4", "")          (the line has the name and the version)
    # Not installed: (False, "MISSING nosuchpackage", "pip install nosuchpackage")
    raise NotImplementedError("Task 1: write check_package")


# Task 2: run all the checks, keep every problem in one list, and write the verdict.
def run_checks(checks):
    """Run each check (a function with no arguments). Return (lines, problems).

    lines is the list of all the lines to print, in order. problems is the list of fixes of the checks that failed.
    One failing check must not stop the others: the person fixing the PC wants the whole list in one go.
    """
    raise NotImplementedError("Task 2: write run_checks")


def verdict(problems):
    """Return the final text. With no problems: "All checks passed."
    Otherwise "Fix these first:" followed by one line " - <fix>" for every problem, each on its own line."""
    raise NotImplementedError("Task 2: write verdict")


# Task 3 (your turn): look at the folders and the data files of the course.
def check_folder(path):
    """Does this folder exist? OK line: "OK      folder data". Failed line: "MISSING folder data",
    and the fix: "create the folder data" (use the folder's own name, Path(path).name)."""
    raise NotImplementedError("Task 3: write check_folder")


def check_csv(path, columns):
    """Is this CSV file there, does its header hold every wanted column, and does it have at least one row?

    Failed lines and fixes, with the file's own name (Path(path).name):
    - no file:        "MISSING orders.csv"            fix "copy orders.csv into the data folder"
    - missing column: "MISSING column qty in orders.csv"     fix "add the column qty to orders.csv"
      (name the first missing column only)
    - no rows below the header:  "MISSING rows in orders.csv"   fix "orders.csv has no rows: copy it again"
    Passed: (True, "OK      orders.csv has 1200 rows", "")  with the real number of rows.
    """
    raise NotImplementedError("Task 3: write check_csv")
