"""The report team for two weeks: week 46 gets approved, week 47 never does. Press Run with this file open."""
from pathlib import Path

from team import run_boss, save_report

HERE = Path(__file__).resolve().parent

for week in (46, 47):
    print("=== Week", week)
    state, path = run_boss(f"Write the weekly report for week {week}.", week)
    print("Supervisor path:", " -> ".join(path))
    print("Facts:", state["facts"])
    print("Report:", state["report"])
    result = state["result"]
    print("Rounds:", result["rounds"], "| approved:", result["approved"])
    print("Saved:", save_report(HERE / "reports", week, result).name)
    print()
