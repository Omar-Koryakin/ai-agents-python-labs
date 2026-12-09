"""Practice models for the lab workspace. Nothing to change in this file.

The lab workspace has no graphics card, so ChatOllama cannot run here. LangChain ships small fake models for exactly
this: they are chain parts like any other, so your chains work the same way with them. On your own PC you swap the
fake for ChatOllama(model="qwen3:8b", ...) and call llm.with_structured_output(Schema) instead of structured().
"""
import json
import re

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.runnables import RunnableLambda


def reply_model():
    """A fake model that always writes the same polite reply to a customer (use it for the reply chain)."""
    return FakeListChatModel(responses=[
        "Dear customer, thank you for your message. Our service team has your pump on the list and will "
        "call you within one working day. Kind regards, Elena, Kestrel Pumps."])


class ClaimReader(BaseChatModel):
    """A fake model that reads a warranty claim with a few rules and answers with JSON text, like a model asked for
    a Claim form: order_number, model, refund_asked and urgency."""

    @property
    def _llm_type(self):
        return "claim-reader"

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        text = str(messages[-1].content)
        order = re.search(r"Order\s+(\d+)", text)
        pump = re.search(r"KP-\d{3}", text)
        low = text.lower()
        refund = "refund" in low
        urgent = refund or "burned" in low or "will not start" in low
        reply = {"order_number": int(order.group(1)) if order else None,
                 "model": pump.group(0) if pump else "KP-200",
                 "refund_asked": refund,
                 "urgency": "high" if urgent else "normal"}
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content=json.dumps(reply)))])


def structured(llm, schema):
    """Stand-in for llm.with_structured_output(schema): the model's JSON text becomes an object of the class."""
    return llm | RunnableLambda(lambda message: schema.model_validate_json(message.content))
