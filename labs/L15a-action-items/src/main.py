"""The finished program, built from your functions. Press Run to read the notes of 1 December and print the checked list."""
from datetime import date
from pathlib import Path

from actions import build_list, check, extract_actions, write_list

HERE = Path(__file__).resolve().parent
TODAY = date(2026, 12, 1)
EXPECTED = {("2026-12-02", "Luis"), ("2026-12-07", "Samuel"), ("2026-12-11", "Elena")}

notes = (HERE / "data" / "meeting_2026-12-01.txt").read_text(encoding="utf-8")
lines, found, skipped = build_list(extract_actions(notes), TODAY)

for line in skipped:
    print("no date, skipped:", line)
missing, extra = check(found, EXPECTED)
print("missing:", missing, "| extra:", extra)
write_list(lines, HERE / "actions.md", TODAY)
print("\n".join(lines))
