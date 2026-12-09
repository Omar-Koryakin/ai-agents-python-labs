# Section project: the support desk chains

Practice lab from the course **[AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)** by Omar Koryakin.

- Time: about 25 to 40 minutes
- Open `lab.ipynb` in Jupyter (or VS Code), run the setup cell, then work through the tasks. Check cells tell you if your answer is right.
- Stuck? The worked answers are in `solution/`.

## Tasks

### 1. Build the reply chain

In src/chain.py, build reply_prompt with two gaps, {customer} and {email}, and a system message that says Elena writes for Kestrel Pumps. Then write make_reply_chain: the template, the model and StrOutputParser joined with the pipe sign. Check your work with the Task1Reply tests in src/test_main.py.

### 2. Read a claim into an object

Write the ClaimInfo form with an order number that may be empty, a model limited to KP-200, KP-350 and KP-500, a refund flag and an urgency of low, normal or high. Then write make_claim_chain: a template with one gap, then structured(llm, ClaimInfo). A structured chain already returns an object, so add no parser after it. Check with the Task2Claim tests.

### 3. Your turn: sort the five claims

Write triage_claims to run your chain over every claim file of the folder with one batch call, two at a time. Then write count_by to count the results by a field, and urgent_orders to list the order numbers of the urgent claims, sorted. Run src/main.py to read Elena's morning list, then check with the Task3Folder tests.

---
Want the full video lessons behind this lab? See the course: [AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)
