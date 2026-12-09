"""The operations assistant: a door (the guard), a router, and one job for each route. Finished: the lab is about
testing it and fixing what the test finds, in tools.py, router.py and guard.py."""
import ollama

from guard import check_input
from manual import search
from router import route
from tools import can_promise, open_tickets, order_status, quote

DESK_TOOLS = [order_status, can_promise, quote, open_tickets]


def run_desk(question, max_steps=4):
    """The agent loop of section 4: the model picks a tool by its description, the tool answers, the model reports."""
    available = {tool.__name__: tool for tool in DESK_TOOLS}
    messages = [{"role": "user", "content": question}]
    for step in range(max_steps):
        response = ollama.chat(model="qwen3:8b", messages=messages, tools=DESK_TOOLS, think=False,
                               options={"temperature": 0, "seed": 42})
        messages.append(response.message)
        if not response.message.tool_calls:
            return response.message.content
        for call in response.message.tool_calls:
            try:
                result = available[call.function.name](**call.function.arguments)
            except Exception as error:
                result = f"Error: {error}"
            messages.append({"role": "tool", "content": result, "tool_name": call.function.name})
    return "Stopped: too many steps."


def ask(question):
    """Answer one question. Returns {"kind": the route, "answer": text, "sources": [labels]}."""
    if not check_input(question):
        return {"kind": "hold", "answer": "HOLD for a person: the message tries to give orders.", "sources": []}
    kind = route(question)
    if kind == "manual":
        label, text = search(question)
        return {"kind": kind, "answer": text, "sources": [label]}
    if kind == "desk":
        return {"kind": kind, "answer": run_desk(question), "sources": []}
    if kind == "greeting":
        return {"kind": kind, "answer": "Hello, this is the Kestrel desk assistant. Ask me about an order, a manual or a price.", "sources": []}
    return {"kind": "other", "answer": "This one is for a person. I can help with orders, stock, prices, tickets and manuals.", "sources": []}
