"""The shapes of the service: what a caller sends (request models) and what the service answers (response models)."""
from pydantic import BaseModel


class Question(BaseModel):
    question: str
    max_steps: int = 5


class Answer(BaseModel):
    answer: str


class OrderOut(BaseModel):
    order_id: int
    company: str
    model: str
    qty: int
    status: str
    promised_date: str


class Email(BaseModel):
    subject: str
    body: str


class Draft(BaseModel):
    reply: str
