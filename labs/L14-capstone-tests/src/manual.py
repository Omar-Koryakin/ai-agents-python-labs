"""The manual search of the assistant: finds the page whose words fit the question best. Finished, nothing to do here.
(In the course the pages sit in a database and are found by meaning. Here a word count does the same job, so the
lab needs no download.)"""
import re
from pathlib import Path

PAGES = Path(__file__).resolve().parent / "data" / "pages.txt"
SKIP = set("a an the of to and or is are was were be by for in on at it its this that what which who how when do does "
           "did i we you our your me my with from has have had can should would will please".split())


def words(text):
    out = set()
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if w not in SKIP:
            out.add(w.rstrip("s") if len(w) > 3 else w)
    return out


def pages():
    """All pages of the knowledge file as (label, text)."""
    blocks = PAGES.read_text(encoding="utf-8").strip().split("\n\n")
    return [(b.splitlines()[0].strip("[]"), " ".join(b.splitlines()[1:])) for b in blocks]


def search(question):
    """The best page for a question: (label, text)."""
    asked = words(question)
    return max(pages(), key=lambda page: len(asked & words(page[0] + " " + page[1])))
