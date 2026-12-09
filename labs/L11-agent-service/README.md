# Section project: the Kestrel agent service

Practice lab from the course **[AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)** by Omar Koryakin.

- Time: about 30 to 45 minutes
- Open `lab.ipynb` in Jupyter (or VS Code), run the setup cell, then work through the tasks. Check cells tell you if your answer is right.
- Stuck? The worked answers are in `solution/`.

## Tasks

### 1. A response model and an endpoint for one order

In src/schemas.py write the response model OrderOut with its six fields. Then in src/main.py write GET /orders/{order_id}: look the order up with rows("orders") and return an OrderOut, and answer 404 when the order does not exist. Check your work with the Task1OrderEndpoint tests.

### 2. Put the agent behind POST /ask

In src/main.py write POST /ask: it takes a Question, runs the agent with the tools and the max_steps the caller sent, and returns an Answer. If the agent raises any error, the caller must read a 503 with the detail MODEL_DOWN. Check with the Task2AskEndpoint tests.

### 3. Your turn: POST /draft-reply

Write the request model Email (subject and body) and the response model Draft (reply) in src/schemas.py, then the endpoint POST /draft-reply in src/main.py. The system message must say never to promise a price or a date. Send the call through run_model, so a model that is down becomes a 503. Check with the Task3DraftReply tests.

---
Want the full video lessons behind this lab? See the course: [AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)
