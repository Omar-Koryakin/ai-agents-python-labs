"""The reply drafter: a request with rules and settings, a conversation with a short memory, and a stream."""
from pathlib import Path

import ollama

MODEL = "qwen3:8b"
SYSTEM_TEXT = ("You write replies for Kestrel Pumps customer service. Be polite and clear, use at most 4 sentences, "
               "sign as Elena Kovac, begin with Dear and the customer's full name, and never promise dates or prices.")


# Task 1: the request. The model only knows the messages you send it.
def build_messages(system_text, email, history=None):
    """Return the list of messages: the system message first, then the history (if any), then the email as the user."""
    # Each message is a dictionary with a role and its content: {"role": "system", "content": system_text}.
    # Order: system, then every message of the history, then {"role": "user", "content": email}.
    raise NotImplementedError("Task 1: write build_messages")


def make_settings(temperature=0, seed=42, num_predict=None):
    """Return the options dictionary for ollama.chat: {"temperature": ..., "seed": ...}."""
    # Add "num_predict" only when a number is given (it stops the answer after that many tokens).
    raise NotImplementedError("Task 1: write make_settings")


def draft_reply(email, history=None, settings=None):
    """Ask the model for a draft reply to one email and return the text, without spaces at the ends."""
    # messages = build_messages(SYSTEM_TEXT, email, history)
    # answer = ollama.chat(model=MODEL, messages=messages, think=False, options=settings or make_settings())
    # The text of the reply is answer.message.content.
    raise NotImplementedError("Task 1: write draft_reply")


# Task 2: the memory. History holds only the user and assistant messages; the system message is added on every call.
def trim_history(history, max_turns):
    """Return a NEW list with only the last max_turns turns. One turn is two messages: the user's and the model's."""
    # Careful with max_turns = 0: history[-0:] is the whole list, not an empty one.
    raise NotImplementedError("Task 2: write trim_history")


def chat_turn(history, text, max_turns=3):
    """One turn of the conversation. Add the user's text to history, ask the model, add its reply, trim, return the reply."""
    # 1. history.append({"role": "user", "content": text})
    # 2. send [system message] + history to ollama.chat (model, messages, think=False, options=make_settings())
    # 3. history.append({"role": "assistant", "content": reply})
    # 4. keep only the last max_turns turns, in the same list: history[:] = trim_history(history, max_turns)
    # 5. return the reply text
    raise NotImplementedError("Task 2: write chat_turn")


# Task 3 (your turn): stream a draft, and draft a whole folder of emails.
def stream_draft(email, show=print):
    """Ask for a draft with stream=True. Call show(piece) for every piece as it arrives.
    Return (the whole text, the number of pieces)."""
    raise NotImplementedError("Task 3: write stream_draft")


def draft_inbox(emails_folder, drafts_folder):
    """Draft a reply for every .txt file in emails_folder, in sorted order, and save each draft in drafts_folder
    under the same file name (create the drafts folder if it is not there). Return the list of file names saved."""
    raise NotImplementedError("Task 3: write draft_inbox")
