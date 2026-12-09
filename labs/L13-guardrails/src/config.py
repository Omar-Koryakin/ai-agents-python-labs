"""Settings from one file, and a log file that records every step."""
import logging
from pathlib import Path

from dotenv import dotenv_values


# Task 1: one place for every setting, and a diary of every step.
def load_settings(path):
    """Read a .env-style file (NAME=value lines, # comments) and return the settings as one dictionary:

        {"model": "qwen3:8b", "options": {"temperature": 0.0, "seed": 42}, "max_chars": 1500, "log_file": <Path>}

    The names in the file are MODEL, TEMPERATURE, SEED, MAX_EMAIL_CHARS and LOG_FILE. log_file is the LOG_FILE value
    as a path in the same folder as the settings file. A name that is missing, or a number that is not a number,
    must raise ValueError with a message that names the setting, for example "missing setting SEED".
    """
    # values = dotenv_values(path) gives a dictionary of text values. Convert: float(...) for TEMPERATURE, int(...) for the others.
    raise NotImplementedError("Task 1: write load_settings")


def get_logger(log_file):
    """A logger that writes one line per message to log_file: the time, a space, the message.

    Use logging.getLogger("guard:" + str(log_file)), level INFO, one logging.FileHandler(log_file, encoding="utf-8")
    with logging.Formatter("%(asctime)s %(message)s"), and set logger.propagate = False. Calling get_logger twice for
    the same file must not add a second handler, or every line would be written twice.
    """
    raise NotImplementedError("Task 1: write get_logger")
