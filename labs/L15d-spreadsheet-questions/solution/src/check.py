"""The check: every number in an answer must appear in a result that a tool returned."""


def numbers(text):
    words = text.replace("$", " ").replace(",", "").split()
    found = set()
    for w in words:
        w = w.strip(".:;()")
        if w.replace(".", "", 1).isdigit():
            found.add(w)
    return found


def unverified(answer, results):
    return sorted(numbers(answer) - numbers(" ".join(results)))
