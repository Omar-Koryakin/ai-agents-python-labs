"""Triage twelve Monday emails, flag the bad answers, and score the prompt. Press Run with this file open."""
import csv
from pathlib import Path

from triage import count_categories, load_labels, score, triage_inbox

HERE = Path(__file__).resolve().parent

results = triage_inbox(HERE / "data" / "emails")
labels = load_labels(HERE / "data" / "labels.csv")

with open(HERE / "triage.csv", "w", newline="", encoding="utf-8") as out:
    writer = csv.writer(out)
    writer.writerow(["file", "category", "urgency", "order_number"])
    for name, result in results.items():
        if result is None:
            writer.writerow([name, "FLAGGED", "", ""])
        else:
            writer.writerow([name, result.category, result.urgency, result.order_number or ""])

print("Counts:", dict(count_categories(results)))
report = score(results, labels)
print("Category right:", report["right"], "out of", report["total"])
print("Flagged for a person:", report["flagged"])
for name, got, wanted in report["wrong"]:
    print("Wrong:", name, "got", got, "wanted", wanted)
