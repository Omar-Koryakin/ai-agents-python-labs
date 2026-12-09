"""The shapes of the service: what a caller sends (request models) and what the service answers (response models)."""
from pydantic import BaseModel


# A finished model, as an example: the caller sends a question, and may set how many steps the agent may take.
class Question(BaseModel):
    question: str
    max_steps: int = 5


class Answer(BaseModel):
    answer: str


# Task 1: write the response model OrderOut, with exactly these six fields:
#   order_id (int), company (str), model (str), qty (int), status (str), promised_date (str)

# Task 3 (your turn): write the request model Email (subject and body, both text)
# and the response model Draft (one field, reply, text).
