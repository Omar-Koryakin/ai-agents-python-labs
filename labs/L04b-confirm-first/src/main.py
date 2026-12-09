"""The order desk with write tools. A scripted person answers the questions. Press Run with this file open."""
import shutil
import tempfile
from pathlib import Path

import tools
from agent import run_agent
from tools import order_status, cancel_order, change_promised_date

HERE = Path(__file__).resolve().parent

# Work on a copy of the orders, so every run starts from the same data.
work = Path(tempfile.mkdtemp())
shutil.copytree(HERE / "data", work / "data")
tools.DATA = work / "data"
tools.LOG_PATH = HERE / "desk.log"
tools.LOG_PATH.write_text("", encoding="utf-8")


def scripted_person(question):
    """Stands in for input(): says yes to orders of Rahman Building Services and to order 11190, and no to the rest."""
    answer = "Rahman" in question or "11190" in question
    print("   The desk asks:", question)
    print("   The person says:", "yes" if answer else "no")
    return answer


tools.confirm = scripted_person
tool_list = [order_status, cancel_order, change_promised_date]

for question in ["Can you cancel order 11198?",
                 "Can you cancel order 11200?",
                 "Can you cancel order 10422?",
                 "Can you cancel order 99999?"]:
    print("Q:", question)
    print("A:", run_agent(question, tool_list))
    print()

print("Order 11198 now:", order_status(11198))
print("Order 11200 now:", order_status(11200))
print("Change a date:", change_promised_date(11190, "2026-12-12"))
print()
print("The log, desk.log:")
print(tools.LOG_PATH.read_text(encoding="utf-8"))
