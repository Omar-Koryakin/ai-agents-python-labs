"""Six emails through the guarded reply writer. Press Run with this file open."""
from pathlib import Path

from config import get_logger, load_settings
from reply import safe_reply

HERE = Path(__file__).resolve().parent
settings = load_settings(HERE / "settings.env")
if settings["log_file"].exists():
    settings["log_file"].unlink()
logger = get_logger(settings["log_file"])

for file in sorted((HERE / "data" / "emails").glob("*.txt")):
    email = file.read_text(encoding="utf-8")
    print(file.name)
    print("   ", safe_reply(email, settings, logger))

print()
print("The log,", settings["log_file"].name + ":")
print(settings["log_file"].read_text(encoding="utf-8"))
