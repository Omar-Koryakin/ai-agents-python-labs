# Section project: the service manual assistant

Practice lab from the course **[AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)** by Omar Koryakin.

- Time: about 30 to 45 minutes
- Open `lab.ipynb` in Jupyter (or VS Code), run the setup cell, then work through the tasks. Check cells tell you if your answer is right.
- Stuck? The worked answers are in `solution/`.

## Tasks

### 1. Write the prompt with numbered sources

In src/ask.py, write build_prompt. It returns two messages: a system rule that says to use only the excerpts, to quote the excerpt number in square brackets after each fact, and to say I do not know when nothing fits, and a user message with the excerpts numbered from 1 and the question at the end. Check with the Task1Prompt tests.

### 2. Ask the model and read the numbers it quotes

Write cited_numbers, which finds the numbers in square brackets in an answer, and ask, which searches, builds your prompt, calls the model and returns the answer together with the sources that were sent. Then run src/main.py and follow each quoted number to its page. Check with the Task2Ask tests.

### 3. Your turn: refuse weak questions and grade the answers

Write ask_safely, which answers I do not know without calling the model when the best chunk scores below MIN_SCORE. Then write grade: for every question of the set, an answer is right only when it cites real sources and one of them is the expected page. Check with the Task3Grade tests.

---
Want the full video lessons behind this lab? See the course: [AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)
