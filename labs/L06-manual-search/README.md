# Section project: search the service manuals by hand

Practice lab from the course **[AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)** by Omar Koryakin.

- Time: about 30 to 45 minutes
- Open `lab.ipynb` in Jupyter (or VS Code), run the setup cell, then work through the tasks. Check cells tell you if your answer is right.
- Stuck? The worked answers are in `solution/`.

## Tasks

### 1. Write cosine and the splitter

In src/search.py, write cosine: the dot product of two vectors divided by their two lengths, and a clear error when the lengths differ. Then write split_text, which cuts a text into chunks of 300 characters that each start 60 characters before the last one ended. Check your work with the Task1Basics tests in src/test_main.py.

### 2. Build the chunks and search them

Write build_chunks, which cuts every page and attaches its stored vector, and search, which scores every chunk against the question vector and returns the best k. Add a where filter like Chroma's, so where={'doc': ...} or {'page': 8} keeps only matching chunks before the scoring. Check with the Task2Search tests.

### 3. Your turn: one answer from every manual

Samuel wants to compare the manuals side by side. Write best_per_manual, which returns the single best chunk of each document, best first, and format_hit, which turns a hit into one readable line with the document, the page and the score. Then run src/main.py and check with the Task3YourTurn tests.

---
Want the full video lessons behind this lab? See the course: [AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)
