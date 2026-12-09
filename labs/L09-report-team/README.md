# Section project: the weekly report team

Practice lab from the course **[AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)** by Omar Koryakin.

- Time: about 35 to 50 minutes
- Open `lab.ipynb` in Jupyter (or VS Code), run the setup cell, then work through the tasks. Check cells tell you if your answer is right.
- Stuck? The worked answers are in `solution/`.

## Tasks

### 1. Write the data worker for a new week

In src/team.py, write week_range (Monday to Sunday of an ISO week) and week_facts, which counts the orders, adds up the sales, counts the orders by model and the tickets for a week and for the week before, all from the files. The data worker needs no model. Check your work with the Task1DataWorker tests in src/test_main.py.

### 2. Write the writer, the reviewer and the round limit

Write writer, reviewer and approved, then run_team: the writer writes, the reviewer answers APPROVED or NOTES, and the writer gets its last report and the notes on the next round. A round limit stops a reviewer who never approves, and the result says whether it was approved. Check with the Task2WriterReviewer tests.

### 3. Your turn: a supervisor, and a report nobody sends by mistake

Write supervisor, which asks the model for the next worker (data, writer or done) and cleans its word, run_boss, which follows that word with a step limit, and save_report, which saves Markdown and says plainly when the reviewer never approved. Then run src/main.py for week 46 and week 47. Check with the Task3Supervisor tests.

---
Want the full video lessons behind this lab? See the course: [AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)
