"""Checks for the lab. Open this file and press Test: each check says what it expects when it fails."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import ollama
from drafter import SYSTEM_TEXT, build_messages, chat_turn, draft_inbox, draft_reply, make_settings, stream_draft, trim_history

EMAILS = Path(__file__).resolve().parent / "data" / "emails"


def reply_of(text):
    return ollama._Obj(message=ollama._Obj(role="assistant", content=text))


class Task1Request(unittest.TestCase):
    def test_messages_have_roles_in_order(self):
        messages = build_messages("Be kind.", "Hello there")
        self.assertEqual(messages, [{"role": "system", "content": "Be kind."}, {"role": "user", "content": "Hello there"}],
                         "the system message comes first, then the email as the user message")

    def test_history_goes_between_system_and_email(self):
        history = [{"role": "user", "content": "first"}, {"role": "assistant", "content": "second"}]
        messages = build_messages("Rules", "third", history)
        self.assertEqual([m["role"] for m in messages], ["system", "user", "assistant", "user"])
        self.assertEqual(messages[-1]["content"], "third", "the new email is the last message")

    def test_settings_default(self):
        self.assertEqual(make_settings(), {"temperature": 0, "seed": 42})

    def test_settings_custom_and_num_predict(self):
        self.assertEqual(make_settings(0.7, seed=7), {"temperature": 0.7, "seed": 7})
        self.assertEqual(make_settings(num_predict=120), {"temperature": 0, "seed": 42, "num_predict": 120})
        self.assertNotIn("num_predict", make_settings(), "leave num_predict out when no number is given")

    def test_draft_reply_sends_rules_and_settings(self):
        fake = mock.Mock(return_value=reply_of("  Dear Test.  "))
        with mock.patch("ollama.chat", fake):
            text = draft_reply("An email")
        kwargs = fake.call_args.kwargs
        self.assertEqual(text, "Dear Test.", "return the text without spaces at the ends (strip)")
        self.assertEqual(kwargs["messages"][0], {"role": "system", "content": SYSTEM_TEXT})
        self.assertEqual(kwargs["messages"][-1], {"role": "user", "content": "An email"})
        self.assertEqual(kwargs["options"], {"temperature": 0, "seed": 42}, "send the settings as options=...")
        self.assertIs(kwargs["think"], False, "pass think=False, as in the lesson")

    def test_draft_reply_for_a_real_email(self):
        text = draft_reply((EMAILS / "late_delivery.txt").read_text(encoding="utf-8"))
        self.assertTrue(text.startswith("Dear Aisha Rahman"), f"the draft should begin with Dear and the full name, got {text[:40]!r}")
        self.assertIn("10422", text)


class Task2Memory(unittest.TestCase):
    def test_trim_keeps_the_last_turns(self):
        history = [{"role": "user" if i % 2 == 0 else "assistant", "content": str(i)} for i in range(10)]
        kept = trim_history(history, 2)
        self.assertEqual([m["content"] for m in kept], ["6", "7", "8", "9"], "two turns are four messages: keep the last four")
        self.assertEqual(len(history), 10, "trim_history returns a new list and leaves the old one alone")

    def test_trim_short_history_unchanged(self):
        history = [{"role": "user", "content": "a"}, {"role": "assistant", "content": "b"}]
        self.assertEqual(trim_history(history, 3), history)

    def test_trim_zero_turns_is_empty(self):
        history = [{"role": "user", "content": "a"}, {"role": "assistant", "content": "b"}]
        self.assertEqual(trim_history(history, 0), [], "zero turns means an empty list; history[-0:] would keep everything")

    def test_chat_turn_remembers_the_answer(self):
        sent = []

        def fake(**kwargs):
            sent.append(list(kwargs["messages"]))
            return reply_of("answer %d" % len(sent))

        history = []
        with mock.patch("ollama.chat", side_effect=fake):
            first = chat_turn(history, "question one", max_turns=3)
            chat_turn(history, "question two", max_turns=3)
        self.assertEqual(first, "answer 1")
        self.assertEqual([m["role"] for m in sent[0]], ["system", "user"])
        self.assertEqual([m["role"] for m in sent[1]], ["system", "user", "assistant", "user"],
                         "the second call must carry the first question and the model's first answer")
        self.assertEqual(sent[1][2]["content"], "answer 1")
        self.assertEqual(len(history), 4, "history ends with user, assistant, user, assistant")

    def test_chat_turn_trims_the_memory(self):
        sent = []

        def fake(**kwargs):
            sent.append(list(kwargs["messages"]))
            return reply_of("a")

        history = []
        with mock.patch("ollama.chat", side_effect=fake):
            for text in ["one", "two", "three", "four"]:
                chat_turn(history, text, max_turns=1)
        self.assertEqual(len(history), 2, "with max_turns=1 only the last question and answer stay")
        self.assertEqual(history[0]["content"], "four")
        self.assertEqual(len(sent[3]), 4, "the last call sends the system message, one old turn and the new question")
        self.assertEqual(sent[3][0]["role"], "system", "the system message is never trimmed away")

    def test_follow_up_with_the_stand_in_model(self):
        history = []
        email = (EMAILS / "pump_hums.txt").read_text(encoding="utf-8")
        chat_turn(history, email, max_turns=2)
        shorter = chat_turn(history, "Please make it shorter.", max_turns=2)
        self.assertTrue(shorter.startswith("Dear"))
        self.assertLess(len(shorter), 150)


class Task3YourTurn(unittest.TestCase):
    def test_stream_calls_show_for_every_piece(self):
        parts = [ollama._Obj(message=ollama._Obj(content=c)) for c in ["Dear ", "Aisha", ", sorry."]]
        fake = mock.Mock(return_value=iter(parts))
        shown = []
        with mock.patch("ollama.chat", fake):
            text, count = stream_draft("An email", show=shown.append)
        self.assertTrue(fake.call_args.kwargs.get("stream"), "ask the model with stream=True")
        self.assertEqual(shown, ["Dear ", "Aisha", ", sorry."], "show gets each piece as it arrives, in order")
        self.assertEqual(text, "Dear Aisha, sorry.")
        self.assertEqual(count, 3)

    def test_stream_with_the_stand_in_model(self):
        email = (EMAILS / "quote_request.txt").read_text(encoding="utf-8")
        text, count = stream_draft(email, show=lambda piece: None)
        self.assertTrue(text.startswith("Dear Maria Santos"))
        self.assertGreater(count, len(text.split()) // 2, "an answer arrives in many pieces, about one for each word")

    def test_draft_inbox_saves_one_file_per_email(self):
        with tempfile.TemporaryDirectory() as tmp:
            emails = Path(tmp) / "emails"
            emails.mkdir()
            for name in ["b_hums.txt", "a_late.txt"]:
                source = {"b_hums.txt": "pump_hums.txt", "a_late.txt": "late_delivery.txt"}[name]
                (emails / name).write_text((EMAILS / source).read_text(encoding="utf-8"), encoding="utf-8")
            (emails / "notes.md").write_text("not an email", encoding="utf-8")
            drafts = Path(tmp) / "drafts"
            saved = draft_inbox(emails, drafts)
            self.assertEqual(saved, ["a_late.txt", "b_hums.txt"], "only .txt files, in sorted order, and return their names")
            self.assertTrue((drafts / "a_late.txt").read_text(encoding="utf-8").startswith("Dear Aisha Rahman"),
                            "each draft is saved under the same name as its email")
            self.assertTrue((drafts / "b_hums.txt").read_text(encoding="utf-8").startswith("Dear Daniel Brooks"))
            self.assertFalse((drafts / "notes.md").exists())

    def test_draft_inbox_all_five(self):
        with tempfile.TemporaryDirectory() as tmp:
            saved = draft_inbox(EMAILS, Path(tmp) / "new" / "drafts")
            self.assertEqual(len(saved), 5, "the inbox holds five emails")


if __name__ == "__main__":
    unittest.main()
