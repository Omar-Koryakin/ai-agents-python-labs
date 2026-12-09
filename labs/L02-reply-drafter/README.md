# Section project: the email reply drafter

Practice lab from the course **[AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)** by Omar Koryakin.

- Time: about 30 to 45 minutes
- Open `lab.ipynb` in Jupyter (or VS Code), run the setup cell, then work through the tasks. Check cells tell you if your answer is right.
- Stuck? The worked answers are in `solution/`.

## Tasks

### 1. Write the request: messages, rules and settings

In src/drafter.py, write build_messages (the system message first, then any history, then the email as the user), make_settings (temperature, seed and an optional num_predict) and draft_reply, which sends them with ollama.chat. Check your work with the Task1Request tests in src/test_main.py.

### 2. Give the drafter a short memory

A follow-up such as make it shorter only works when the earlier messages travel with it, and a list that grows forever gets slow. Write trim_history, which keeps the last few turns, and chat_turn, which adds both messages to the history and trims it. Check with the Task2Memory tests.

### 3. Your turn: stream a draft and draft the whole inbox

Write stream_draft, which asks with stream=True, shows every piece as it arrives and counts the pieces, and draft_inbox, which drafts every email in a folder and saves each draft under the same file name. Then run src/main.py and read the drafts. Check with the Task3YourTurn tests.

---
Want the full video lessons behind this lab? See the course: [AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)
