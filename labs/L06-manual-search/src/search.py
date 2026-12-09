"""Search the Kestrel Pumps manuals by meaning, with no database: cosine similarity, chunks and a filter by hand."""
import math

from store import chunk_vector, load_pages, question_vector

SIZE = 300
OVERLAP = 60


# Task 1 ---------------------------------------------------------------------------------------------------------
def cosine(a, b):
    """The cosine similarity of two vectors: the dot product divided by the two lengths."""
    raise NotImplementedError("Task 1: write cosine")


def split_text(text, size=SIZE, overlap=OVERLAP):
    """Cut a text into chunks of at most size characters, each starting overlap characters before the last one ended."""
    raise NotImplementedError("Task 1: write split_text")


# Task 2 ---------------------------------------------------------------------------------------------------------
def build_chunks():
    """Every chunk of every page as a dictionary: doc, page, n, text and vector."""
    raise NotImplementedError("Task 2: cut every page of load_pages() and attach chunk_vector(doc, page, n)")


def search(question, k=3, where=None):
    """The k chunks closest to the question, best first, each with doc, page, n, text and score (4 decimals).
    where keeps only chunks whose fields match, for example {"doc": "KP-350_service_manual.pdf", "page": 8}."""
    raise NotImplementedError("Task 2: write search")


# Task 3 ---------------------------------------------------------------------------------------------------------
def best_per_manual(question):
    """The single best chunk of each document, best first: three answers to compare, one from every document."""
    raise NotImplementedError("Task 3: write best_per_manual")


def format_hit(hit):
    """One line a person can read, for example: KP-350_service_manual.pdf p. 8 (score 0.71)"""
    raise NotImplementedError("Task 3: write format_hit")
