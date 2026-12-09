# Meeting notes into action items

Practice lab from the course **[AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)** by Omar Koryakin.

- Time: about 30 to 45 minutes
- Open `lab.ipynb` in Jupyter (or VS Code), run the setup cell, then work through the tasks. Check cells tell you if your answer is right.
- Stuck? The worked answers are in `solution/`.

## Tasks

### 1. The form and the call: Action, Actions, extract_actions

In src/actions.py write the pydantic models Action (owner, task, due_words) and Actions (a list of Action), then extract_actions(notes): ask the model with the RULES message and the notes, give the form as format, and check the answer with model_validate_json. Check your work with the Task1Form tests.

### 2. The calendar: to_date and build_list

Write to_date(words, today): the model copies the deadline words and Python finds the real date, including the new word tomorrow. Then write build_list, which returns the Markdown lines, the set of found pairs and the actions it had to skip because they have no date. Check with the Task2Calendar tests.

### 3. Your turn: check the list and write the file

Write check(found, expected), which returns the sorted lists of what is missing and what is extra, and write_list, which saves the Markdown list with a heading. Then press Run on src/main.py and read the printed check. Check with the Task3Check tests.

---
Want the full video lessons behind this lab? See the course: [AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)
