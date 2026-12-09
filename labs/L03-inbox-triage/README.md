# Section project: triage the whole inbox

Practice lab from the course **[AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)** by Omar Koryakin.

- Time: about 30 to 45 minutes
- Open `lab.ipynb` in Jupyter (or VS Code), run the setup cell, then work through the tasks. Check cells tell you if your answer is right.
- Stuck? The worked answers are in `solution/`.

## Tasks

### 1. Ask for JSON and check it with pydantic

In src/triage.py, write the Triage model (Literal words for category and urgency, int or None for the order number), ask_triage, which wraps the email in tags and passes the schema as format=, and parse_triage, which returns None when the answer does not fit. Check with the Task1Shape tests.

### 2. Retry a bad answer, then flag it

A model sometimes answers in prose or invents a category. Write triage_email, which asks again with a new seed and then gives up with None, and triage_inbox, which does that for every email in a folder. A flagged email goes to a person, and the run never crashes. Check with the Task2RetryOrFlag tests.

### 3. Your turn: score the prompt against the labels

Write score, which compares each category with the label a person wrote and lists the wrong ones and the flagged ones separately, and count_categories, which tallies the accepted answers. Then run src/main.py and read which emails you should read yourself. Check with the Task3YourTurn tests.

---
Want the full video lessons behind this lab? See the course: [AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)
