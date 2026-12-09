"""A practice stand-in for the ollama package, made so the lab runs without downloading a model.

The lab workspace has no graphics card and no language model, so this small file answers in place of qwen3:8b.
It works like the real model in the ways this course needs:
- with tools, it reads each tool's name and description, picks the one that fits the question best, and fills
  the arguments from the question (numbers, pump models such as KP-350, company names);
- after a tool result, it answers in a sentence built from that result;
- without tools, it answers the practice questions of the lab from answers.json (as text, or as JSON when you
  pass format=).

Your code stays exactly the same as on your own PC: `import ollama`, `ollama.chat(...)`, `response.message`.
On your PC, delete this file and the real ollama package answers instead.
"""
import inspect
import json
import re
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_STOP = set("a an the of to and or is are was were be by for in on at it its this that what which who how when do does "
            "did one i we you our your me my with from has have had can could would will please tell give get".split())
_SAME = {"cost": "price", "costs": "price", "pay": "price", "arrive": "delivery", "arrival": "delivery",
         "deliver": "delivery", "shipped": "status", "ship": "status", "available": "free", "left": "free",
         "placed": "company", "customer": "company", "latest": "last", "recent": "last", "newest": "last"}


class _Obj(dict):
    """A reply you can read both ways, like the real package: reply.message.content or reply["message"]["content"]."""

    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError:
            return None


def _get(m, key):
    return m.get(key) if isinstance(m, dict) else getattr(m, key, None)


def _words(text):
    out = set()
    for w in re.findall(r"[a-z]+", str(text).lower()):
        if w in _STOP:
            continue
        w = _SAME.get(w, w)
        out.add(w)
        if len(w) > 3 and w.endswith("s"):
            out.add(w[:-1])
    return out


def _tool_info(tool):
    """name, description, [(parameter, type)] of a Python function or of a tool written as a dictionary."""
    if callable(tool):
        sig = inspect.signature(tool)
        params = [(p.name, p.annotation if p.annotation is not inspect.Parameter.empty else str)
                  for p in sig.parameters.values()]
        return tool.__name__, inspect.getdoc(tool) or "", params
    fn = tool.get("function", tool)
    props = (fn.get("parameters") or {}).get("properties") or {}
    kinds = {"integer": int, "number": float}
    return fn.get("name", ""), fn.get("description", ""), [(k, kinds.get(v.get("type"), str)) for k, v in props.items()]


def _arguments(params, question):
    models = re.findall(r"KP-\d{3}", question)
    rest = re.sub(r"KP-\d{3}", " ", question)
    numbers = [int(n) for n in re.findall(r"(?<![\w.-])\d+(?![\w.])", rest)]
    big = [n for n in numbers if n >= 1000]
    small = [n for n in numbers if n < 1000]
    names = re.findall(r"(?:of|for|from|by|to)\s+((?:[A-Z][\w&'.-]*\s?)+)", question)
    quoted = re.findall(r"\"([^\"]+)\"|'([^']+)'", question)
    args = {}
    for name, kind in params:
        low = name.lower()
        if kind in (int, float):
            pick = (big or small) if ("id" in low or "order" in low or "number" in low) else (small or big)
            if pick:
                args[name] = kind(pick.pop(0))
        elif "model" in low and models:
            args[name] = models.pop(0)
        elif names and any(k in low for k in ("company", "customer", "name", "who")):
            args[name] = names[0].strip().rstrip("?.!,")
        elif quoted:
            args[name] = next(q for q in quoted[0] if q)
        elif models:
            args[name] = models.pop(0)
        elif names:
            args[name] = names[0].strip().rstrip("?.!,")
    return args


def _pick_tool(tools, question):
    asked = _words(question)
    best, score = None, -1
    for tool in tools:
        name, doc, params = _tool_info(tool)
        s = len(asked & _words(name.replace("_", " ") + " " + doc))
        if s > score:
            best, score = (name, params), s
    # tools whose names and descriptions say nothing: the model still has to choose, and takes the first one
    return best


def _answers():
    p = _HERE / "answers.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def _scripted(text, want_json):
    low = str(text).lower()
    for row in _answers():
        if all(k.lower() in low for k in row.get("if", [])):
            if want_json and "json" in row:
                return json.dumps(row["json"])
            return row.get("say", json.dumps(row.get("json", "")))
    return "{}" if want_json else "I can only answer the practice questions of this lab."


def chat(model=None, messages=None, tools=None, think=None, options=None, format=None, stream=False, **kwargs):
    """Answer like ollama.chat. Returns a reply with .message (role, content, tool_calls)."""
    messages = list(messages or [])
    if not messages:
        raise ValueError("messages is empty: send at least one message with a role and its content")
    for m in messages:
        if _get(m, "role") not in ("system", "user", "assistant", "tool"):
            raise ValueError("every message needs a role: system, user, assistant or tool (got %r)" % (_get(m, "role"),))
    last = messages[-1]
    if _get(last, "role") == "tool":
        results = []
        for m in reversed(messages):
            if _get(m, "role") != "tool":
                break
            results.insert(0, str(_get(m, "content")))
        content = "Here is what I found. " + " ".join(results)
        message = _Obj(role="assistant", content=content, tool_calls=None)
    else:
        question = next((str(_get(m, "content")) for m in reversed(messages) if _get(m, "role") == "user"), "")
        if tools:
            name, params = _pick_tool(tools, question)
            call = _Obj(function=_Obj(name=name, arguments=_arguments(params, question)))
            message = _Obj(role="assistant", content="", tool_calls=[call])
        else:
            message = _Obj(role="assistant", content=_scripted(question, format is not None), tool_calls=None)
    reply = _Obj(model=model, message=message, done=True)
    if stream:
        words = re.findall(r"\S+\s*", message.content or "")
        return iter([_Obj(model=model, message=_Obj(role="assistant", content=w), done=False) for w in words])
    return reply
