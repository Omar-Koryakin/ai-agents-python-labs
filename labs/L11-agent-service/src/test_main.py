"""Checks for the lab. Open this file and press Test: each check says what it expects when it fails."""
import unittest
from unittest import mock

import ollama
from fastapi.testclient import TestClient

import schemas
from main import app

client = TestClient(app)


def schema_class(name, task):
    cls = getattr(schemas, name, None)
    if cls is None:
        raise AssertionError(f"schemas.py needs a class {name} (Task {task})")
    return cls


def broken_model(*args, **kwargs):
    raise ConnectionError("Ollama is not running")


class Task1OrderEndpoint(unittest.TestCase):
    def test_order_out_has_six_fields(self):
        cls = schema_class("OrderOut", 1)
        self.assertEqual(set(cls.model_fields), {"order_id", "company", "model", "qty", "status", "promised_date"})

    def test_get_an_order(self):
        reply = client.get("/orders/10422")
        self.assertEqual(reply.status_code, 200, f"GET /orders/10422 answered {reply.status_code}: is the endpoint written?")
        body = reply.json()
        self.assertEqual(body["order_id"], 10422)
        self.assertEqual(body["company"], "Rahman Building Services")
        self.assertEqual(body["model"], "KP-350")
        self.assertEqual(body["qty"], 2, "qty should be a number, not text: convert it with int(...)")
        self.assertEqual(body["status"], "shipped")
        self.assertEqual(body["promised_date"], "2026-11-20")

    def test_only_the_six_fields_come_back(self):
        body = client.get("/orders/10421").json()
        self.assertEqual(set(body), {"order_id", "company", "model", "qty", "status", "promised_date"},
                         "the response model decides what the caller sees: return an OrderOut and nothing else")

    def test_unknown_order_is_a_404(self):
        reply = client.get("/orders/99999")
        self.assertEqual(reply.status_code, 404, "an order that does not exist is a 404, not a 200 with a message")
        self.assertIn("99999", reply.json()["detail"])

    def test_text_instead_of_a_number_is_a_422(self):
        self.assertEqual(client.get("/orders/abc").status_code, 422, "declare the parameter as order_id: int")


class Task2AskEndpoint(unittest.TestCase):
    def test_ask_runs_the_agent(self):
        reply = client.post("/ask", json={"question": "How many KP-500 pumps are free to sell today?"})
        self.assertEqual(reply.status_code, 200, f"POST /ask answered {reply.status_code}: is the endpoint written?")
        self.assertIn("0 free to sell", reply.json()["answer"])

    def test_ask_answers_with_the_answer_model_only(self):
        body = client.post("/ask", json={"question": "Is order 10422 shipped?"}).json()
        self.assertEqual(set(body), {"answer"})
        self.assertIn("status shipped", body.get("answer", ""))

    def test_a_missing_question_is_a_422(self):
        reply = client.post("/ask", json={})
        self.assertEqual(reply.status_code, 422)
        self.assertIn("question", str(reply.json()["detail"]), "the 422 should name the missing field: question")

    def test_max_steps_reaches_the_agent(self):
        body = client.post("/ask", json={"question": "How many KP-200 pumps are free to sell?", "max_steps": 1}).json()
        self.assertEqual(body.get("answer"), "Stopped: too many steps.",
                         "pass max_steps=q.max_steps to run_agent: with one step the agent cannot finish")

    def test_a_model_that_is_down_gives_a_503(self):
        with mock.patch("ollama.chat", broken_model):
            reply = client.post("/ask", json={"question": "How many KP-200 pumps are free to sell?"})
        self.assertEqual(reply.status_code, 503, "catch the error of the agent and raise HTTPException(status_code=503)")
        self.assertIn("did not answer", reply.json()["detail"])


class Task3DraftReply(unittest.TestCase):
    email = {"subject": "Order 10422 still not delivered",
             "body": "Hi, our order 10422 was promised for last Friday and has not arrived. Where is it?\nAisha Rahman"}

    def test_the_models_exist(self):
        self.assertEqual(set(schema_class("Email", 3).model_fields), {"subject", "body"})
        self.assertEqual(set(schema_class("Draft", 3).model_fields), {"reply"})

    def test_draft_reply_returns_a_draft(self):
        reply = client.post("/draft-reply", json=self.email)
        self.assertEqual(reply.status_code, 200, f"POST /draft-reply answered {reply.status_code}: is the endpoint written?")
        body = reply.json()
        self.assertEqual(set(body), {"reply"})
        self.assertIn("Aisha", body["reply"])

    def test_the_rule_never_promise_is_sent_to_the_model(self):
        with mock.patch("ollama.chat", wraps=ollama.chat) as spy:
            client.post("/draft-reply", json=self.email)
        self.assertTrue(spy.called, "the endpoint should call the model")
        system = " ".join(m["content"] for m in spy.call_args.kwargs["messages"] if m["role"] == "system").lower()
        self.assertIn("never promise", system, "the system message must tell the model: Never promise a price or a date")
        user = " ".join(m["content"] for m in spy.call_args.kwargs["messages"] if m["role"] == "user")
        self.assertIn("Order 10422 still not delivered", user)
        self.assertIn("Aisha Rahman", user)

    def test_a_missing_body_is_a_422(self):
        reply = client.post("/draft-reply", json={"subject": "Hello"})
        self.assertEqual(reply.status_code, 422)
        self.assertIn("body", str(reply.json()["detail"]))

    def test_a_model_that_is_down_gives_a_503(self):
        with mock.patch("ollama.chat", broken_model):
            reply = client.post("/draft-reply", json=self.email)
        self.assertEqual(reply.status_code, 503, "send the call through run_model: it turns the error into a 503")


if __name__ == "__main__":
    unittest.main()
