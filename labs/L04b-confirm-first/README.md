# Tools that change things: confirm first

Practice lab from the course **[AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)** by Omar Koryakin.

- Time: about 30 to 45 minutes
- Open `lab.ipynb` in Jupyter (or VS Code), run the setup cell, then work through the tasks. Check cells tell you if your answer is right.
- Stuck? The worked answers are in `solution/`.

## Tasks

### 1. Write the log and the question to a person

In src/tools.py, write log_action, which adds one line with the time to desk.log, and confirmed, which calls the confirm function with a question, writes the question and the answer to the log, and counts anything but True as no. Check your work with the Task1LogAndAsk tests in src/test_main.py.

### 2. Write a tool that changes data, but asks first

Write cancel_order and its one-sentence description. A shipped or unknown order is refused without asking anyone, a no changes nothing, and only a yes sets the status to cancelled in the file. Every outcome goes in the log. Run src/main.py to watch an agent use it, then check with the Task2Cancel tests.

### 3. Your turn: a second write tool and the list of tools that need a yes

Write change_promised_date(order_id, new_date) with the same care: check the date first, refuse orders that are shipped, show the person the old and the new date, and log everything. Then fill NEEDS_YES with the tools that change something. Check with the Task3YourTurn tests.

---
Want the full video lessons behind this lab? See the course: [AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)
