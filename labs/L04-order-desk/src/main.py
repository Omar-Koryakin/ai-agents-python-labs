"""The order desk: six questions from the sales team, answered by your agent. Press Run with this file open."""
from agent import run_agent
from tools import order_status, stock_level, price_of, last_order

tool_list = [order_status, stock_level, price_of, last_order]
questions = [
    "Is order 10422 shipped, and when was it promised?",
    "Which company placed order 10421, and what did it order?",
    "How many KP-500 pumps are free to sell today?",
    "What does one KP-350 cost, delivery included?",
    "Is there an order 99999?",
    "What is the last order of Rahman Building Services?",
]

for question in questions:
    print("Q:", question)
    print("A:", run_agent(question, tool_list))
    print()
