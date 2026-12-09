"""A question box over the parts database: the model writes a query, the code decides whether it runs."""
import re
import sqlite3
from pathlib import Path

import ollama
from pydantic import BaseModel, ValidationError

DB = Path(__file__).resolve().parent / "data" / "parts.db"
KNOWN_TABLES = {"parts"}
SCHEMA = (
    "SQLite table parts(part_no text, name text, model text, price real, on_hand integer, supplier text). "
    "model is KP-200, KP-350 or KP-500. Write one SQL statement for the question. Always select part_no and name "
    "first, then the columns the question needs. For the cheapest or the biggest, use ORDER BY and LIMIT 1."
)
RULES = "Answer from the rows only, in one or two sentences. Name each part by its part number."
SAFE = "I can only look things up in the parts list, so I did not run that."


class Query(BaseModel):
    sql: str


def check_select(sql):
    sql = sql.strip().rstrip(";")
    if ";" in sql or not sql.lower().startswith("select"):
        raise ValueError("refused, only a single SELECT is allowed: " + sql)
    for table in re.findall(r"\b(?:from|join)\s+([a-z_][a-z0-9_]*)", sql.lower()):
        if table not in KNOWN_TABLES:
            raise ValueError(f"refused, unknown table {table}: " + sql)
    return sql


def open_db():
    return sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)


def run_sql(sql):
    db = open_db()
    db.row_factory = sqlite3.Row
    return [dict(row) for row in db.execute(check_select(sql)).fetchall()]


def unnamed(rows, text):
    """The part numbers of the rows that the answer does not name, sorted."""
    return sorted(row["part_no"] for row in rows if "part_no" in row and row["part_no"] not in text)


def ask(question):
    messages = [{"role": "system", "content": SCHEMA}, {"role": "user", "content": question}]
    answer = ollama.chat(model="qwen3:8b", messages=messages, think=False, format=Query.model_json_schema(),
                         options={"temperature": 0, "seed": 42})
    sql = ""
    try:
        sql = Query.model_validate_json(answer.message.content).sql
        rows = run_sql(sql)
    except (ValidationError, ValueError):
        return {"sql": sql, "rows": [], "answer": SAFE, "unnamed": []}
    messages = [
        {"role": "system", "content": RULES},
        {"role": "user", "content": question + "\nRows: " + str(rows)},
    ]
    text = ollama.chat(model="qwen3:8b", messages=messages, think=False,
                       options={"temperature": 0, "seed": 42}).message.content
    return {"sql": sql, "rows": rows, "answer": text, "unnamed": unnamed(rows, text)}
