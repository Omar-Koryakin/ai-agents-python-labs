# Section project: check your setup with one script

Practice lab from the course **[AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)** by Omar Koryakin.

- Time: about 25 to 40 minutes
- Open `lab.ipynb` in Jupyter (or VS Code), run the setup cell, then work through the tasks. Check cells tell you if your answer is right.
- Stuck? The worked answers are in `solution/`.

## Tasks

### 1. Check the Python version and a package

In src/check_setup.py, write check_python and check_package. Each one returns three things: True or False, one line to print that starts with OK or MISSING, and the fix to suggest. Compare the versions as tuples, and catch PackageNotFoundError. Check your work with the Task1Checks tests.

### 2. Collect every problem and print the verdict

Write run_checks and verdict in src/check_setup.py. run_checks calls every check, keeps all the lines and puts the fix of each failed check into one list of problems, so one failure never hides the next. verdict prints a pass or the list. Run src/main.py, then check with the Task2Verdict tests.

### 3. Your turn: check the folders and the data files

Kestrel's assistant is useless without its files, so the checker must test them too. Write check_folder and check_csv: the file must exist, its header must hold the wanted columns, and it must have rows. Name the first missing column in the fix. Run src/main.py again, then check with the Task3DataFiles tests.

---
Want the full video lessons behind this lab? See the course: [AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)
