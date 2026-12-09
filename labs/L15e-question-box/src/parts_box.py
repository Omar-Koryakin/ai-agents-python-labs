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


# Task 1: the guard. check_select(sql) returns the clean statement, or raises ValueError("refused, ...").
#   - strip the spaces and the closing semicolon; then no ";" may be left inside, and the text must start with select
#     (capital letters do not matter);
#   - every table after FROM or JOIN must be in KNOWN_TABLES. Hint: re.findall(r"\b(?:from|join)\s+([a-z_][a-z0-9_]*)", sql.lower())
#   The message of the error starts with the word refused and ends with the statement, so a person can read why.
def check_select(sql):
    raise NotImplementedError("Task 1: write check_select")


# Task 2: the second lock, a read-only connection.
# open_db() connects to DB with the address  file:<path>?mode=ro  and uri=True, written f"file:{DB.as_posix()}?mode=ro".
# run_sql(sql) runs check_select first, then the query on open_db(), and returns the rows as dictionaries
# (db.row_factory = sqlite3.Row, and dict(row) for each row), so the model reads on_hand: 4 and not just a 4.
def open_db():
    raise NotImplementedError("Task 2: write open_db")


def run_sql(sql):
    raise NotImplementedError("Task 2: write run_sql")


# Task 3 (your turn): the whole question box, with a safe answer.
# unnamed(rows, text): the part numbers of the rows that the text does not name, sorted. Rows without a part_no are ignored.
#
# ask(question) returns a dictionary {"sql", "rows", "answer", "unnamed"}:
#   1. ask the model for the SQL (SCHEMA as the system message, format=Query.model_json_schema()), and run it with run_sql;
#   2. if the answer is not a valid Query, or run_sql refuses (ValueError, which pydantic's ValidationError is too),
#      do not run anything: return {"sql": <what the model wrote, or "">, "rows": [], "answer": SAFE, "unnamed": []};
#   3. otherwise make a second call, RULES as the system message and the question plus "\nRows: " plus str(rows) as the
#      user message, and return its text as the answer, with the unnamed parts of the rows.
def unnamed(rows, text):
    raise NotImplementedError("Task 3: write unnamed")


def ask(question):
    raise NotImplementedError("Task 3: write ask")
