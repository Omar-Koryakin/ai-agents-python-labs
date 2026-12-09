"""check_setup: one script that tests a PC and prints OK or exactly what to fix. It only reads, it changes nothing.

Every check returns three things: ok (True or False), one line to print, and the fix to suggest when it failed
(an empty string when it passed). A line starts with "OK      " or "MISSING ", like the lines in the lesson.
"""
import csv
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path


def check_python(minimum=(3, 10), current=None):
    """Is this Python at least the minimum version? current is for testing; None means the Python running this."""
    current = tuple(current or sys.version_info[:3])
    text = ".".join(str(n) for n in current)
    if current >= tuple(minimum):
        return True, f"OK      Python {text}", ""
    wanted = ".".join(str(n) for n in minimum)
    return False, f"MISSING Python {text}", f"install Python {wanted} or newer"


def check_package(name):
    """Is the package installed? Return the same three things as check_python."""
    try:
        return True, f"OK      {name} {version(name)}", ""
    except PackageNotFoundError:
        return False, f"MISSING {name}", f"pip install {name}"


def run_checks(checks):
    """Run each check (a function with no arguments). Return (lines, problems)."""
    lines, problems = [], []
    for check in checks:
        ok, line, fix = check()
        lines.append(line)
        if not ok:
            problems.append(fix)
    return lines, problems


def verdict(problems):
    """Return the final text: a pass, or the list of fixes."""
    if not problems:
        return "All checks passed."
    return "Fix these first:\n" + "\n".join(" - " + p for p in problems)


def check_folder(path):
    """Does this folder exist?"""
    name = Path(path).name
    if Path(path).is_dir():
        return True, f"OK      folder {name}", ""
    return False, f"MISSING folder {name}", f"create the folder {name}"


def check_csv(path, columns):
    """Is this CSV file there, does its header hold every wanted column, and does it have at least one row?"""
    path = Path(path)
    name = path.name
    if not path.is_file():
        return False, f"MISSING {name}", f"copy {name} into the data folder"
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames or []
        for column in columns:
            if column not in header:
                return False, f"MISSING column {column} in {name}", f"add the column {column} to {name}"
        count = sum(1 for _ in reader)
    if count == 0:
        return False, f"MISSING rows in {name}", f"{name} has no rows: copy it again"
    return True, f"OK      {name} has {count} rows", ""
