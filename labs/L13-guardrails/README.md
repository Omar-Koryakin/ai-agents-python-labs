# Guardrails: inputs, outputs and hidden instructions

Practice lab from the course **[AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)** by Omar Koryakin.

- Time: about 30 to 45 minutes
- Open `lab.ipynb` in Jupyter (or VS Code), run the setup cell, then work through the tasks. Check cells tell you if your answer is right.
- Stuck? The worked answers are in `solution/`.

## Tasks

### 1. Read the settings from one file and log every step

In src/config.py, write load_settings, which reads src/settings.env and turns the values into numbers, with a clear error that names a missing or wrong setting, and get_logger, which writes one line with the time for every message to a file. Check your work with the Task1Settings tests in src/test_main.py.

### 2. Write the input guard and the hidden-instruction detector

In src/guard.py, write find_hidden_instruction, which finds a phrase that tries to give orders even when capitals or line breaks hide it, and check_input, which refuses an empty email, a hidden instruction and an email that is too long, and says why. Check with the Task2InputGuard tests.

### 3. Your turn: the output guard and the guarded reply writer

Write check_output in src/guard.py, which stops a forbidden word and a number the email never contained, and safe_reply in src/reply.py, which logs each step, calls the guards around the writer and holds anything that fails for a person. Run src/main.py and read the log. Check with the Task3OutputAndPipeline tests.

---
Want the full video lessons behind this lab? See the course: [AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)
