# Testing and fixing the operations assistant

Practice lab from the course **[AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)** by Omar Koryakin.

- Time: about 30 to 45 minutes
- Open `lab.ipynb` in Jupyter (or VS Code), run the setup cell, then work through the tasks. Check cells tell you if your answer is right.
- Stuck? The worked answers are in `solution/`.

## Tasks

### 1. Write the grader and read the first score

In src/run_tests.py write grade(row, result): a question passes only when the route that came back is the route of the row and the expected pattern is found, capital letters ignored, in the answer and the sources together. Then press Run on run_tests.py and read the score. Check with the Task1Grade tests.

### 2. Fix the tools: descriptions and two bugs

Three desk questions fail, and the router was right each time, so the fault is in the tools. In src/tools.py give can_promise and quote a description of one full sentence, because the model chooses by it. Then fix the two bugs: the stock tool must count only the pumps free to sell, and the quote must charge the delivery fee once. Check with the Task2Tools tests.

### 3. Your turn: the router and the guard, 20 of 20

Run run_tests.py again. The questions that still fail are not tool faults: some went to the wrong route, and two messages got through the guard. Read each FAIL line, find the word or the phrase that is missing in src/router.py or src/guard.py, and add it. Keep going until the score is 20 of 20, then check with the Task3RouterAndGuard tests.

---
Want the full video lessons behind this lab? See the course: [AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)
