"""The agent loop: ask the model, run the tools it asks for, give it the results, repeat until it answers."""
import ollama


def run_agent(question, tool_list, max_steps=5):
    # Task 2: write the loop, the way we built it in the lesson.
    # 1. A dictionary from each tool's name to the tool:  {tool.__name__: tool for tool in tool_list}
    # 2. The messages list starts with the question, role "user".
    # 3. Repeat at most max_steps times:
    #    - ask the model: ollama.chat(model="qwen3:8b", messages=messages, tools=tool_list,
    #                                 think=False, options={"temperature": 0, "seed": 42})
    #    - add response.message to the messages
    #    - no tool_calls in the answer: return response.message.content
    #    - else, for each call: run the tool with call.function.arguments, and add the result as a message
    #      {"role": "tool", "content": result, "tool_name": call.function.name}
    #      If the tool raises an error, send "Error: ..." as the result instead, so the agent never crashes.
    # 4. After max_steps without an answer, return "Stopped: too many steps."
    raise NotImplementedError("Task 2: write the agent loop")
