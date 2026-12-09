# Section project: the order desk assistant

Practice lab from the course **[AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)** by Omar Koryakin.

- Time: about 30 to 45 minutes
- Open `lab.ipynb` in Jupyter (or VS Code), run the setup cell, then work through the tasks. Check cells tell you if your answer is right.
- Stuck? The worked answers are in `solution/`.

## Tasks

### 1. Write the stock and price tools

In src/tools.py, write stock_level and price_of. Read the CSV files in src/data, return one clear sentence each, and give every tool a one-sentence description, because the model chooses its tools by their descriptions. Check your work with the Task1Tools tests in src/test_main.py.

### 2. Write the agent loop and answer six questions

In src/agent.py, write run_agent: ask the model, run the tool it asks for, send the result back, and stop after max_steps. A tool error must come back to the model as an Error message instead of crashing the agent. Then run src/main.py and read the six answers. Check with the Task2Loop tests.

### 3. Your turn: the last order of a company

Write last_order(company) in src/tools.py with its own one-sentence description, so the agent can answer the last desk question: take the company's order with the latest order date. Run src/main.py again, then check with the Task3YourTool tests.

---
Want the full video lessons behind this lab? See the course: [AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)
