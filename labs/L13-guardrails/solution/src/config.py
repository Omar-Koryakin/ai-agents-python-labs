"""Settings from one file, and a log file that records every step."""
import logging
from pathlib import Path

from dotenv import dotenv_values


def load_settings(path):
    """Read a .env-style file (NAME=value lines, # comments) and return the settings as one dictionary."""
    path = Path(path)
    values = dotenv_values(path)

    def need(name, kind=str):
        text = values.get(name)
        if text is None or text == "":
            raise ValueError(f"missing setting {name} in {path.name}")
        try:
            return kind(text)
        except ValueError:
            raise ValueError(f"{name} must be a number, got {text!r}") from None

    return {
        "model": need("MODEL"),
        "options": {"temperature": need("TEMPERATURE", float), "seed": need("SEED", int)},
        "max_chars": need("MAX_EMAIL_CHARS", int),
        "log_file": path.parent / need("LOG_FILE"),
    }


def get_logger(log_file):
    """A logger that writes one line per message to log_file: the time, a space, the message."""
    logger = logging.getLogger("guard:" + str(log_file))
    logger.setLevel(logging.INFO)
    logger.propagate = False
    if not logger.handlers:
        handler = logging.FileHandler(log_file, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
        logger.addHandler(handler)
    return logger
