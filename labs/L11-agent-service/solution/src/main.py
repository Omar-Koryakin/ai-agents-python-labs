"""The Kestrel agent service. There is no open port in this workspace, so test_main.py calls it with TestClient.
Run test_main.py with the Test button after every task."""
import threading

import ollama
from fastapi import FastAPI, HTTPException

from agent import run_agent
from schemas import Answer, Draft, Email, OrderOut, Question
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


@app.get("/orders/{order_id}")
def get_order(order_id: int) -> OrderOut:
    for row in rows("orders"):
        if row["order_id"] == str(order_id):
            return OrderOut(order_id=order_id, company=row["company"], model=row["model"], qty=int(row["qty"]),
                            status=row["status"], promised_date=row["promised_date"])
    raise HTTPException(status_code=404, detail=f"No order {order_id}.")


@app.post("/ask")
def ask(q: Question) -> Answer:
    try:
        with lock:
            text = run_agent(q.question, TOOLS, max_steps=q.max_steps)
    except Exception:
        raise HTTPException(status_code=503, detail=MODEL_DOWN)
    return Answer(answer=text)


@app.post("/draft-reply")
def draft_reply(email: Email) -> Draft:
    messages = [
        {"role": "system", "content": "You write replies for Kestrel Pumps customer service: three short, friendly "
                                      "sentences. Never promise a price or a date."},
        {"role": "user", "content": email.subject + "\n\n" + email.body},
    ]
    return Draft.model_validate_json(run_model(messages, Draft))
