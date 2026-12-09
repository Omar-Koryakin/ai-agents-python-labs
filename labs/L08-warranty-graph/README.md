# Section project: the warranty claim agent

Practice lab from the course **[AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)** by Omar Koryakin.

- Time: about 30 to 45 minutes
- Open `lab.ipynb` in Jupyter (or VS Code), run the setup cell, then work through the tasks. Check cells tell you if your answer is right.
- Stuck? The worked answers are in `solution/`.

## Tasks

### 1. Write the nodes that read and check a claim

In src/nodes.py, write read_claim, which finds the order number, the pump model and the refund amount in the claim text, and check_policy, which compares the claim with the exclusions of the warranty policy. Each node returns a dictionary with only the fields it changes, plus one line for the log. Check with the Task1Nodes tests.

### 2. Route the claim and pause before the refund

In src/graph.py, write route, which names the next node from the decision and the refund amount, and build_graph, which connects the nodes with a conditional edge. Compile it with a memory and a pause before the refund node, so a refund waits for the operations manager. Run src/main.py, then check with the Task2Graph tests.

### 3. Your turn: small refunds need no approval

The policy only asks for approval above 500 dollars. Write the refund_small node, send covered refunds of 500 dollars or less to it from route, and add it to the graph with an edge to the end. The big refund must still pause. Check with the Task3SmallRefund tests.

---
Want the full video lessons behind this lab? See the course: [AI Agents & Agentic AI with Python, Ollama & n8n](https://www.udemy.com/course/ai-agents-with-python-ollama-n8n-free-local-automation/?referralCode=3CFFC396868F9AE22ECE)
