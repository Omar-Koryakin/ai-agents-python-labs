# Invoice fields from text files

Practice lab from the course **[AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)** by Omar Koryakin.

- Time: about 30 to 45 minutes
- Open `lab.ipynb` in Jupyter (or VS Code), run the setup cell, then work through the tasks. Check cells tell you if your answer is right.
- Stuck? The worked answers are in `solution/`.

## Tasks

### 1. Read the invoices into an Invoice form

In src/invoices.py write the Invoice model (supplier, number and date as text, net, vat and total as float), then read_invoice(text), which asks the model with the form as format and checks the answer, and read_all(folder), which reads every .txt invoice in file name order. Check with the Task1Reading tests.

### 2. Check the totals and the dates

Write adds_up(invoice) and date_ok(invoice). A sum of decimals must be rounded to two places on both sides before it is compared. A date must be a real calendar day inside the November batch. Check your work with the Task2Checks tests.

### 3. Your turn: flag the bad invoices

Write review(invoices), which returns the good invoices and a dictionary of the flagged ones with the reasons: does not add up, bad date, duplicate number. Then write grand_total(good). Press Run on src/main.py and read which invoices were flagged. Check with the Task3Review tests.

---
Want the full video lessons behind this lab? See the course: [AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)
