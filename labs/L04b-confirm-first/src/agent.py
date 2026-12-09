"""The agent loop of the section, finished: ask the model, run the tools it asks for, give it the results, repeat."""
import ollama


def run_agent(question, tool_list, max_steps=5):
    available = {tool.__name__: tool for tool in tool_list}
    messages = [{"role": "user", "content": question}]
    for step in range(max_steps):
        response = ollama.chat(model="qwen3:8b", messages=messages, tools=tool_list,
                               think=False, options={"temperature": 0, "seed": 42})
        messages.append(response.message)
        if not response.message.tool_calls:
            return response.message.content
        for call in response.message.tool_calls:
            print("step", step + 1, call.function.name, dict(call.function.arguments))
            try:
                result = available[call.function.name](**call.function.arguments)
            except Exception as error:
                result = f"Error: {error}"
            messages.append({"role": "tool", "content": result, "tool_name": call.function.name})
    return "Stopped: too many steps."
