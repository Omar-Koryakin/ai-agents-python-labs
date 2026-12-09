"""The reply drafter: a request with rules and settings, a conversation with a short memory, and a stream."""
from pathlib import Path

import ollama

MODEL = "qwen3:8b"
SYSTEM_TEXT = ("You write replies for Kestrel Pumps customer service. Be polite and clear, use at most 4 sentences, "
               "sign as Elena Kovac, begin with Dear and the customer's full name, and never promise dates or prices.")


def build_messages(system_text, email, history=None):
    """Return the list of messages: the system message first, then the history (if any), then the email as the user."""
    return [{"role": "system", "content": system_text}, *(history or []), {"role": "user", "content": email}]


def make_settings(temperature=0, seed=42, num_predict=None):
    """Return the options dictionary for ollama.chat: {"temperature": ..., "seed": ...}."""
    options = {"temperature": temperature, "seed": seed}
    if num_predict is not None:
        options["num_predict"] = num_predict
    return options


def draft_reply(email, history=None, settings=None):
    """Ask the model for a draft reply to one email and return the text, without spaces at the ends."""
    messages = build_messages(SYSTEM_TEXT, email, history)
    answer = ollama.chat(model=MODEL, messages=messages, think=False, options=settings or make_settings())
    return answer.message.content.strip()


def trim_history(history, max_turns):
    """Return a NEW list with only the last max_turns turns. One turn is two messages: the user's and the model's."""
    if max_turns <= 0:
        return []
    return list(history[-2 * max_turns:])


def chat_turn(history, text, max_turns=3):
    """One turn of the conversation. Add the user's text to history, ask the model, add its reply, trim, return the reply."""
    history.append({"role": "user", "content": text})
    messages = [{"role": "system", "content": SYSTEM_TEXT}] + history
    answer = ollama.chat(model=MODEL, messages=messages, think=False, options=make_settings())
    reply = answer.message.content.strip()
    history.append({"role": "assistant", "content": reply})
    history[:] = trim_history(history, max_turns)
    return reply


def stream_draft(email, show=print):
    """Ask for a draft with stream=True. Call show(piece) for every piece as it arrives.
    Return (the whole text, the number of pieces)."""
    messages = build_messages(SYSTEM_TEXT, email)
    stream = ollama.chat(model=MODEL, messages=messages, think=False, options=make_settings(), stream=True)
    pieces = []
    for part in stream:
        piece = part["message"]["content"]
        show(piece)
        pieces.append(piece)
    return "".join(pieces).strip(), len(pieces)


def draft_inbox(emails_folder, drafts_folder):
    """Draft a reply for every .txt file in emails_folder, in sorted order, and save each draft in drafts_folder
    under the same file name (create the drafts folder if it is not there). Return the list of file names saved."""
    Path(drafts_folder).mkdir(parents=True, exist_ok=True)
    saved = []
    for file in sorted(Path(emails_folder).glob("*.txt")):
        draft = draft_reply(file.read_text(encoding="utf-8"))
        Path(drafts_folder, file.name).write_text(draft, encoding="utf-8")
        saved.append(file.name)
    return saved
