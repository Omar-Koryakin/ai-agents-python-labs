"""Checks for the lab. Open this file and press Test: each check says what it expects when it fails."""
import unittest
from pathlib import Path

from graph import build_graph, route
from nodes import check_policy, read_claim, refund_small

CLAIMS = Path(__file__).resolve().parent / "data" / "claims"


def claim(number):
    return (CLAIMS / f"claim_{number:02d}.txt").read_text(encoding="utf-8")


SMALL = ("Warranty claim\nOrder 10900\n\nKP-200, serial K2-26-00001, installed 2026-09-01. The pump will not start. "
         "We would like a refund of 320 dollars.")


def run(text, thread="t1"):
    graph = build_graph()
    config = {"configurable": {"thread_id": thread}}
    graph.invoke({"text": text, "log": []}, config)
    return graph, config


class Task1Nodes(unittest.TestCase):
    def test_read_claim_finds_the_order_the_model_and_the_refund(self):
        update = read_claim({"text": claim(5)})
        self.assertEqual((update["order_number"], update["model"], update["refund_amount"]), (10731, "KP-350", 1890),
                         "claim 5 is order 10731, a KP-350, and asks for a refund of 1,890 dollars")

    def test_read_claim_without_a_refund_gives_zero(self):
        self.assertEqual(read_claim({"text": claim(1)})["refund_amount"], 0)

    def test_a_node_returns_only_the_fields_it_changes(self):
        update = read_claim({"text": claim(1)})
        self.assertEqual(set(update), {"order_number", "model", "refund_amount", "log"},
                         "return a dictionary with just these four fields, never the whole state")
        self.assertEqual(len(update["log"]), 1, "log is a list with one line: the state adds it to the earlier lines")

    def test_a_good_claim_is_covered(self):
        update = check_policy({"text": claim(1)})
        self.assertEqual(update["decision"], "covered")
        self.assertEqual(len(update["log"]), 1)

    def test_a_missing_phase_is_not_covered(self):
        update = check_policy({"text": claim(2)})
        self.assertEqual(update["decision"], "not_covered")
        self.assertIn("missing phase", update["reason"], "name the exclusion in the reason")

    def test_frost_is_not_covered(self):
        update = check_policy({"text": claim(4)})
        self.assertEqual(update["decision"], "not_covered")
        self.assertIn("frost", update["reason"])

    def test_a_refund_claim_is_covered_when_nothing_is_excluded(self):
        self.assertEqual(check_policy({"text": claim(5)})["decision"], "covered")


class Task2Graph(unittest.TestCase):
    def test_route_names(self):
        self.assertEqual(route({"decision": "not_covered", "refund_amount": 0}), "reject")
        self.assertEqual(route({"decision": "not_covered", "refund_amount": 900}), "reject",
                         "a claim the policy does not cover is rejected, whatever it asks for")
        self.assertEqual(route({"decision": "covered", "refund_amount": 0}), "repair")
        self.assertEqual(route({"decision": "covered", "refund_amount": 1890}), "refund")

    def test_a_covered_claim_goes_to_the_repair(self):
        graph, config = run(claim(1))
        values = graph.get_state(config).values
        self.assertEqual(values["decision"], "covered")
        self.assertIn("repair", values["reply"])
        self.assertEqual(graph.get_state(config).next, (), "the run reached the end")

    def test_an_excluded_claim_is_rejected_with_the_reason(self):
        graph, config = run(claim(2))
        values = graph.get_state(config).values
        self.assertEqual(values["decision"], "not_covered")
        self.assertIn("missing phase", values["reply"])
        self.assertFalse(values.get("refund_paid"))

    def test_the_log_grows_one_line_per_node(self):
        graph, config = run(claim(1))
        self.assertEqual(len(graph.get_state(config).values["log"]), 3, "read, check, repair: three lines")

    def test_a_big_refund_waits_for_approval(self):
        graph, config = run(claim(5))
        state = graph.get_state(config)
        self.assertEqual(state.next, ("refund",), "interrupt_before=['refund'] should stop the graph before that node")
        self.assertFalse(state.values.get("refund_paid"), "nothing is paid before the approval")

    def test_after_the_approval_the_refund_is_paid(self):
        graph, config = run(claim(5))
        graph.invoke(None, config)
        values = graph.get_state(config).values
        self.assertTrue(values["refund_paid"])
        self.assertIn("1890", values["reply"])
        self.assertEqual(graph.get_state(config).next, ())

    def test_two_claims_do_not_mix(self):
        graph = build_graph()
        for thread, number in (("a", 5), ("b", 1)):
            graph.invoke({"text": claim(number), "log": []}, {"configurable": {"thread_id": thread}})
        self.assertEqual(graph.get_state({"configurable": {"thread_id": "a"}}).next, ("refund",))
        self.assertEqual(graph.get_state({"configurable": {"thread_id": "b"}}).values["order_number"], 10388)


class Task3SmallRefund(unittest.TestCase):
    def test_the_node_pays_and_writes_the_letter(self):
        update = refund_small({"order_number": 10900, "refund_amount": 320})
        self.assertTrue(update["refund_paid"])
        self.assertIn("320", update["reply"])
        self.assertEqual(len(update["log"]), 1)

    def test_the_limit_is_500_dollars(self):
        covered = {"decision": "covered"}
        self.assertEqual(route({**covered, "refund_amount": 320}), "refund_small")
        self.assertEqual(route({**covered, "refund_amount": 500}), "refund_small", "500 or less needs no approval")
        self.assertEqual(route({**covered, "refund_amount": 501}), "refund", "above 500 needs the operations manager")

    def test_a_small_refund_runs_without_a_pause(self):
        graph, config = run(SMALL)
        state = graph.get_state(config)
        self.assertEqual(state.next, (), "a refund of 320 dollars must not wait for approval")
        self.assertTrue(state.values["refund_paid"])
        self.assertIn("320", state.values["reply"])

    def test_the_big_refund_still_waits(self):
        graph, config = run(claim(5))
        self.assertEqual(graph.get_state(config).next, ("refund",))

    def test_all_five_claims(self):
        decisions = []
        for number in range(1, 6):
            graph, config = run(claim(number), thread=f"c{number}")
            decisions.append(graph.get_state(config).values["decision"])
        self.assertEqual(decisions, ["covered", "not_covered", "covered", "not_covered", "covered"])


if __name__ == "__main__":
    unittest.main()
