"""Checks for the lab. Open this file and press Test: each check says what it expects when it fails."""
import unittest
from unittest import mock

from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from chain import (ClaimInfo, make_claim_chain, make_reply_chain, reply_prompt, triage_claims, count_by,
                   urgent_orders, CLAIMS)
from fakes import ClaimReader


def recording_model(seen, text="Thank you."):
    """A model that is only a function: it keeps the finished prompt it was given and answers with fixed text."""
    def run(prompt_value):
        seen.append(prompt_value.to_string())
        return AIMessage(content=text)
    return RunnableLambda(run)


class Task1Reply(unittest.TestCase):
    def test_the_template_has_two_gaps(self):
        self.assertIsNotNone(reply_prompt, "reply_prompt is still None: build it with ChatPromptTemplate.from_messages")
        self.assertEqual(sorted(reply_prompt.input_variables), ["customer", "email"],
                         "the human message needs the gaps {customer} and {email}, and nothing else in braces")

    def test_the_gaps_are_filled_and_elena_speaks_for_kestrel(self):
        seen = []
        chain = make_reply_chain(recording_model(seen))
        chain.invoke({"customer": "Aisha Rahman", "email": "My pump hums."})
        self.assertIn("Aisha Rahman", seen[0], "the customer's name should reach the model")
        self.assertIn("My pump hums.", seen[0], "the email text should reach the model")
        self.assertIn("Kestrel Pumps", seen[0], "the system message should say who writes: Elena at Kestrel Pumps")

    def test_the_chain_ends_in_plain_text(self):
        chain = make_reply_chain(FakeListChatModel(responses=["Hello Aisha."]))
        answer = chain.invoke({"customer": "Aisha", "email": "Hi"})
        self.assertIsInstance(answer, str, "end the chain with StrOutputParser(): without it the answer is an AIMessage")
        self.assertEqual(answer, "Hello Aisha.")


class Task2Claim(unittest.TestCase):
    def test_the_form_has_four_fields(self):
        self.assertEqual(set(ClaimInfo.model_fields), {"order_number", "model", "refund_asked", "urgency"})

    def test_a_claim_becomes_an_object(self):
        chain = make_claim_chain(ClaimReader())
        result = chain.invoke({"claim": (CLAIMS / "claim_01.txt").read_text(encoding="utf-8")})
        self.assertNotIsInstance(result, str, "a structured chain returns an object: do not add StrOutputParser after it")
        self.assertIsInstance(result, ClaimInfo)
        self.assertEqual((result.order_number, result.model, result.refund_asked, result.urgency),
                         (10388, "KP-200", False, "normal"))

    def test_a_refund_claim_is_urgent(self):
        result = make_claim_chain(ClaimReader()).invoke({"claim": (CLAIMS / "claim_05.txt").read_text(encoding="utf-8")})
        self.assertEqual((result.order_number, result.refund_asked, result.urgency), (10731, True, "high"))

    def test_the_order_number_may_be_empty(self):
        result = make_claim_chain(ClaimReader()).invoke({"claim": "My KP-350 is noisy."})
        self.assertIsNone(result.order_number, "declare it as int | None = None so a claim without a number still works")

    def test_a_model_outside_the_list_is_refused(self):
        wrong = recording_model([], '{"order_number": 1, "model": "KP-999", "refund_asked": false, "urgency": "normal"}')
        with self.assertRaises(Exception, msg="model must be a Literal of KP-200, KP-350 and KP-500, so KP-999 is refused"):
            make_claim_chain(wrong).invoke({"claim": "Order 1, KP-999"})


class Task3Folder(unittest.TestCase):
    def setUp(self):
        self.results = triage_claims(make_claim_chain(ClaimReader()))

    def test_one_result_per_claim_in_file_order(self):
        self.assertEqual([r.order_number for r in self.results], [10388, 10105, 10612, 10044, 10731])

    def test_it_uses_one_batch_call_two_at_a_time(self):
        chain = mock.Mock()
        chain.batch.return_value = []
        triage_claims(chain)
        chain.batch.assert_called_once()
        self.assertEqual(len(chain.batch.call_args.args[0]), 5, "pass the list of five {'claim': text} dictionaries")
        self.assertEqual(chain.batch.call_args.kwargs["config"], {"max_concurrency": 2})
        chain.invoke.assert_not_called()

    def test_count_by_urgency(self):
        self.assertEqual(count_by(self.results, "urgency"), {"normal": 2, "high": 3})
        self.assertEqual(count_by(self.results, "model"), {"KP-200": 2, "KP-350": 2, "KP-500": 1})

    def test_urgent_orders_sorted(self):
        self.assertEqual(urgent_orders(self.results), [10105, 10612, 10731])

    def test_urgent_orders_skip_claims_without_a_number(self):
        silent = [ClaimInfo(order_number=None, model="KP-200", refund_asked=False, urgency="high"),
                  ClaimInfo(order_number=7, model="KP-200", refund_asked=False, urgency="high")]
        self.assertEqual(urgent_orders(silent), [7])


if __name__ == "__main__":
    unittest.main()
