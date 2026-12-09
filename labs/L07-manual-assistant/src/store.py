"""The lab's stored data. Nothing to change in this file.

The lab workspace has no embedding model, so the vectors were made once on a PC with nomic-embed-text and saved in
data/vectors.json (768 numbers per chunk and per lab question, rounded to 4 decimals). The pages of the three Kestrel
Pumps documents are in data/pages.json: the KP-200 manual, the KP-350 manual and the warranty policy.
"""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
_vectors = None


def load_pages():
    """A list of {"doc": file name, "page": page number counted from 1, "text": the text of the page}."""
    return json.loads((DATA / "pages.json").read_text(encoding="utf-8"))["pages"]


def _load_vectors():
    global _vectors
    if _vectors is None:
        _vectors = json.loads((DATA / "vectors.json").read_text(encoding="utf-8"))
    return _vectors


def chunk_vector(doc, page, n):
    """The stored vector of chunk number n (counted from 0) of one page, made with size 300 and overlap 60."""
    return _load_vectors()["chunks"][f"{doc}|{page}|{n}"]


def question_vector(question):
    """The stored vector of one of the lab's questions (the questions listed in main.py and in the tests)."""
    questions = _load_vectors()["questions"]
    if question not in questions:
        raise KeyError(f"No stored vector for {question!r}: this workspace cannot embed new text, "
                       "so search only the lab's own questions.")
    return questions[question]


def load_question_set():
    """The grading set: a list of {"question", "doc", "page"}. doc and page are None when the manuals cannot answer."""
    return json.loads((DATA / "question_set.json").read_text(encoding="utf-8"))
