"""The Kestrel agent service. There is no open port in this workspace, so test_main.py calls it with TestClient.
Run test_main.py with the Test button after every task."""
import threading

import ollama
from fastapi import FastAPI, HTTPException

from agent import run_agent
from schemas import Answer, Question
from tools import order_status, price_of, rows, stock_level

app = FastAPI()
lock = threading.Lock()                      # one request at a time reaches the model
TOOLS = [order_status, stock_level, price_of]
MODEL_DOWN = "The model did not answer. Try again in a minute."


def run_model(messages, shape=None):
    """Every model call that is not the agent goes through here: one lock, one error. Returns the text."""
    schema = shape.model_json_schema() if shape else None
    try:
        with lock:
            answer = ollama.chat(model="qwen3:8b", messages=messages, think=False, format=schema,
                                 options={"temperature": 0, "seed": 42})
    except Exception:
        raise HTTPException(status_code=503, detail=MODEL_DOWN)
    return answer.message.content


@app.get("/health")
def health():
    return {"status": "ok"}


# Task 1: GET /orders/{order_id}
# The function takes order_id: int (a text like /orders/abc then gets a 422 for free) and returns an OrderOut.
# Look the order up with rows("orders") from tools.py (the column order_id is text in the file, qty is a number).
# An order that does not exist is the caller's mistake: raise HTTPException(status_code=404, detail="No order 99999.")


# Task 2: POST /ask
# It takes a Question and returns an Answer. Run run_agent(q.question, TOOLS, max_steps=q.max_steps) inside
# `with lock:` and a try. If the agent raises any error, answer 503 with the detail MODEL_DOWN.


# Task 3 (your turn): POST /draft-reply
# It takes an Email and returns a Draft. Use run_model, with a system message that tells the model to write
# three short, friendly sentences and never to promise a price or a date, and the subject and body as the user message.
# Turn the text it returns into a Draft with Draft.model_validate_json(...).
