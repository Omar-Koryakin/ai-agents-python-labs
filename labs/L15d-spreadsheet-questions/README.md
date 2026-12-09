# Questions about a spreadsheet

Practice lab from the course **[AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)** by Omar Koryakin.

- Time: about 30 to 45 minutes
- Open `lab.ipynb` in Jupyter (or VS Code), run the setup cell, then work through the tasks. Check cells tell you if your answer is right.
- Stuck? The worked answers are in `solution/`.

## Tasks

### 1. Write the count and hours tools

In src/tools.py write count_tickets(status) and hours_total(model). Read data/tickets.csv with the csv module, return the exact sentence given in the comments, and give each tool a one-sentence description, because the model chooses its tool by that description. Check your work with the Task1Tools tests.

### 2. Check every number in an answer

In src/check.py write numbers(text), which finds the numbers written in a text, and unverified(answer, results), which lists the numbers of the answer that no tool result contains. A number the model calculated itself is unverified even when it is right. Check with the Task2Check tests.

### 3. Your turn: a top list and a total

Write top_issues(n) and total_hours() with their own descriptions, so the agent can answer which three issues come up most often, and how many hours all tickets took. Press Run on src/main.py and read the five answers: the check should list no unverified number. Check with the Task3YourTools tests.

---
Want the full video lessons behind this lab? See the course: [AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)
