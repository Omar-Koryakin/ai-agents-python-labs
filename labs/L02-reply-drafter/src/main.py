"""Elena's inbox: five drafts saved, a conversation with memory, and one streamed draft. Press Run with this file open."""
from pathlib import Path

from drafter import chat_turn, draft_inbox, stream_draft

HERE = Path(__file__).resolve().parent

print("1. The five emails of the inbox")
for name in draft_inbox(HERE / "data" / "emails", HERE / "drafts"):
    print("   saved", name)

print()
print("2. A conversation about one email, remembering only the last two turns")
history = []
email = (HERE / "data" / "emails" / "pump_hums.txt").read_text(encoding="utf-8")
for text in [email, "Please make it shorter.", "Now make it warmer."]:
    reply = chat_turn(history, text, max_turns=2)
    print("   Elena asked:", text.splitlines()[0][:50])
    print("   Draft:", reply)
    print("   messages kept in memory:", len(history))

print()
print("3. The same first draft, streamed")
text, pieces = stream_draft(email, show=lambda piece: print(piece, end="", flush=True))
print()
print(pieces, "pieces")
