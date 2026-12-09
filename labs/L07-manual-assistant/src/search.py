"""The search of the section 6 project, finished for you: cosine, split_text, build_chunks and search. Nothing to change."""
import math

from store import chunk_vector, load_pages, question_vector

SIZE = 300
OVERLAP = 60


def cosine(a, b):
    """The cosine similarity of two vectors: the dot product divided by the two lengths."""
    if len(a) != len(b):
        raise ValueError(f"The vectors must have the same length, got {len(a)} and {len(b)}")
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


def split_text(text, size=SIZE, overlap=OVERLAP):
    """Cut a text into chunks of at most size characters, each starting overlap characters before the last one ended."""
    if overlap >= size:
        raise ValueError("The overlap must be smaller than the size, or the splitter never moves forward")
    chunks = []
    start = 0
    while start < len(text):
        chunks.append(text[start:start + size])
        if start + size >= len(text):
            break
        start += size - overlap
    return chunks


def build_chunks():
    """Every chunk of every page as a dictionary: doc, page, n, text and vector."""
    chunks = []
    for page in load_pages():
        for n, text in enumerate(split_text(page["text"])):
            chunks.append({"doc": page["doc"], "page": page["page"], "n": n, "text": text,
                           "vector": chunk_vector(page["doc"], page["page"], n)})
    return chunks


CHUNKS = None


def search(question, k=3, where=None):
    """The k chunks closest to the question, best first, each with doc, page, n, text and score (4 decimals).
    where keeps only chunks whose fields match, for example {"doc": "KP-350_service_manual.pdf", "page": 8}."""
    global CHUNKS
    if CHUNKS is None:
        CHUNKS = build_chunks()
    vector = question_vector(question)
    where = where or {}
    scored = []
    for chunk in CHUNKS:
        if all(chunk[key] == value for key, value in where.items()):
            scored.append({"doc": chunk["doc"], "page": chunk["page"], "n": chunk["n"], "text": chunk["text"],
                           "score": round(cosine(vector, chunk["vector"]), 4)})
    scored.sort(key=lambda hit: hit["score"], reverse=True)
    return scored[:k]


def best_per_manual(question):
    """The single best chunk of each document, best first: three answers to compare, one from every document."""
    seen = {}
    for hit in search(question, k=1000):
        seen.setdefault(hit["doc"], hit)
    return sorted(seen.values(), key=lambda hit: hit["score"], reverse=True)


def format_hit(hit):
    """One line a person can read, for example: KP-350_service_manual.pdf p. 8 (score 0.71)"""
    return f"{hit['doc']} p. {hit['page']} (score {hit['score']:.2f})"
