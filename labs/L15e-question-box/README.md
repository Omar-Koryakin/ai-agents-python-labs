# A question box over a small database

Practice lab from the course **[AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)** by Omar Koryakin.

- Time: about 30 to 45 minutes
- Open `lab.ipynb` in Jupyter (or VS Code), run the setup cell, then work through the tasks. Check cells tell you if your answer is right.
- Stuck? The worked answers are in `solution/`.

## Tasks

### 1. Write the guard: one SELECT on a known table

In src/parts_box.py write check_select(sql): clean the text, refuse anything that is not a single SELECT, and refuse a table that is not in KNOWN_TABLES, so even sqlite_master stays closed. The error message starts with the word refused. Check your work with the Task1Guard tests.

### 2. Open the database read-only and run the query

Write open_db(), which opens parts.db with the address ending in ?mode=ro, so the connection itself refuses to write, and run_sql(sql), which runs check_select first and returns the rows as dictionaries. Two independent locks are safer than one. Check with the Task2ReadOnly tests.

### 3. Your turn: the question box with a safe answer

Write unnamed(rows, text) and ask(question). When the model's answer is not a valid query or the guard refuses it, nothing runs and the caller gets the safe answer. Otherwise the second call answers from the rows. Press Run on src/main.py and read what happened to each of the seven questions. Check with the Task3QuestionBox tests.

---
Want the full video lessons behind this lab? See the course: [AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)
