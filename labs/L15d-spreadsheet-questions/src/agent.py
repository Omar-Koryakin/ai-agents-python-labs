"""The agent loop from section 4, finished. ask() returns the answer and the list of results the tools gave,
because the check of Task 2 compares the two."""
import ollama

from tools import count_tickets, hours_total, top_issues, total_hours

TOOLS = [count_tickets, hours_total, top_issues, total_hours]


def ask(question, max_steps=5):
    available = {tool.__name__: tool for tool in TOOLS}
    messages = [{"role": "user", "content": question}]
    results = []
    for step in range(max_steps):
        response = ollama.chat(model="qwen3:8b", messages=messages, tools=TOOLS, think=False,
                               options={"temperature": 0, "seed": 42})
        messages.append(response.message)
        if not response.message.tool_calls:
            return response.message.content, results
        for call in response.message.tool_calls:
            try:
                result = available[call.function.name](**call.function.arguments)
            except Exception as error:
                result = f"Error: {error}"
            results.append(result)
            messages.append({"role": "tool", "content": result, "tool_name": call.function.name})
    return "Stopped: too many steps.", results
