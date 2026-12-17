import unittest
from datetime import timedelta
from decimal import Decimal

from offline.demo import AS_OF, Queue, fixtures


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.queue = Queue()
        self.rows = fixtures()
        self.line = self.rows[1]
        self.key = ("USMF", "102")
        self.queue.evaluate(self.line)

    def test_fixture_oracle(self):
        for row in self.rows:
            with self.subTest(source=row["source"], company=row["company"]):
                self.assertEqual(str(self.queue.evaluate(row)), row["expected"])
        self.assertEqual(len(self.queue.cases), 5)
        self.assertEqual(self.queue.cases["USMF", "107"]["remaining"], Decimal("0.25"))

    def test_company_isolation(self):
        self.queue.evaluate(self.rows[-1])
        self.assertEqual(self.queue.cases[self.key]["risk"], "High")
        self.assertEqual(self.queue.cases["DEMF", "102"]["risk"], "Critical")

    def test_repeat_run_with_next_day(self):
        self.queue.evaluate(self.line)
        self.queue.evaluate(self.line, AS_OF + timedelta(days=1))
        self.assertEqual(len(self.queue.history), 1)
        self.assertEqual(self.queue.cases[self.key]["days"], 9)

    def test_threshold_edges(self):
        for days, expected in [(1,"Low"), (3,"Low"), (4,"Medium"), (7,"Medium"),
                               (8,"High"), (14,"High"), (15,"Critical")]:
            row = dict(self.line, confirmed=str(AS_OF - timedelta(days=days)))
            self.assertEqual(self.queue.evaluate(row), expected)

    def test_config(self):
        for bad in [(0, 8, 15), (5, 4, 8), (1, 2, 2)]:
            with self.assertRaises(ValueError):
                Queue(bad)
        self.assertEqual(Queue((1, 2, 3)).evaluate(self.line), "Critical")

    def test_partial_history(self):
        self.queue.evaluate(dict(self.line, received="70"))
        self.assertEqual([e[2]["remaining"] for e in self.queue.history], [60, 30])

    def test_promise_missed_then_revised(self):
        self.queue.act(self.key, "buyer", "Call", AS_OF)
        self.queue.evaluate(self.line)
        self.assertEqual(self.queue.cases[self.key]["status"], "InFollowUp")
        self.queue.evaluate(self.line, AS_OF + timedelta(days=1))
        self.queue.act(self.key, "buyer", "Retry", AS_OF + timedelta(days=2))
        self.assertEqual(self.queue.cases[self.key]["status"], "Escalated")

    def test_reopen_and_clear_owner(self):
        self.queue.act(self.key, "buyer", "Contacted", AS_OF)
        self.queue.evaluate(dict(self.line, confirmed="2026-12-30"))
        self.queue.act(self.key, "lead", "Reviewed", close=True)
        self.queue.evaluate(self.line)
        self.assertEqual(len(self.queue.cases), 1)
        self.assertEqual(self.queue.cases[self.key]["owner"], "")
        self.assertIsNone(self.queue.cases[self.key]["promise"])
        self.assertEqual(self.queue.cases[self.key]["status"], "New")

    def test_bad_actions(self):
        for action in [dict(close=True), dict(promise=AS_OF - timedelta(days=1))]:
            with self.assertRaises(ValueError):
                self.queue.act(self.key, "buyer", "Invalid", **action)
        with self.assertRaises(ValueError):
            self.queue.act(self.key, "buyer", "  ")
        self.assertEqual(len(self.queue.history), 1)

    def test_cancellation_and_inactive_lock(self):
        self.queue.evaluate(dict(self.line, status="Canceled"))
        with self.assertRaises(ValueError):
            self.queue.act(self.key, "buyer", "Call")
        self.assertEqual(self.queue.cases[self.key]["status"], "Resolved")
