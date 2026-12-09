"""The service manual assistant: find the chunks, number them in the prompt, ask, and check the numbers cited."""
import re

import ollama

from search import search
from store import load_question_set

MODEL = "qwen3:8b"
MIN_SCORE = 0.5
REFUSAL = "I do not know: nothing in the manuals fits this question."


def build_prompt(question, hits):
    """The messages for the model: a system rule, then the numbered excerpts and the question."""
    system = ("You answer questions about Kestrel Pumps products. Use only the numbered excerpts you are given. "
              "After each fact, write the number of the excerpt it came from in square brackets, like [1]. "
              "If the excerpts do not answer the question, say: I do not know.")
    excerpts = "\n".join(f"[{i}] {hit['doc']} p. {hit['page']}: {hit['text']}" for i, hit in enumerate(hits, 1))
    return [{"role": "system", "content": system},
            {"role": "user", "content": f"Excerpts:\n{excerpts}\n\nQuestion: {question}"}]


def cited_numbers(answer):
    """The source numbers an answer quotes, like [2], in the order they first appear and without repeats."""
    numbers = []
    for found in re.findall(r"\[(\d+)\]", answer):
        if int(found) not in numbers:
            numbers.append(int(found))
    return numbers


def ask(question, k=3):
    """Search, build the prompt, ask the model. Returns {"answer": text, "sources": the hits that were sent}."""
    hits = search(question, k=k)
    reply = ollama.chat(model=MODEL, messages=build_prompt(question, hits), think=False,
                        options={"temperature": 0, "seed": 42})
    return {"answer": reply.message.content, "sources": hits}


def ask_safely(question, k=3):
    """Like ask, but when the best chunk scores below MIN_SCORE the model is not asked at all."""
    hits = search(question, k=1)
    if not hits or hits[0]["score"] < MIN_SCORE:
        return {"answer": REFUSAL, "sources": []}
    return ask(question, k=k)


def grade(question_set):
    """Ask every question of the set with ask_safely. An answer is right when it cites at least one source, every
    number it cites is a source that was really sent, and one of them is the expected document and page.
    A question with no expected page is right when the answer is a refusal with no sources.
    Returns {"right": number, "total": number, "misses": [the questions answered wrongly]}."""
    right, misses = 0, []
    for item in question_set:
        result = ask_safely(item["question"])
        sources = result["sources"]
        if item["doc"] is None:
            ok = "I do not know" in result["answer"] and not sources
        else:
            numbers = cited_numbers(result["answer"])
            ok = (bool(numbers) and all(1 <= n <= len(sources) for n in numbers)
                  and any(sources[n - 1]["doc"] == item["doc"] and sources[n - 1]["page"] == item["page"]
                          for n in numbers))
        if ok:
            right += 1
        else:
            misses.append(item["question"])
    return {"right": right, "total": len(question_set), "misses": misses}
