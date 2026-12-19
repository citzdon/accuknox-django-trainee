from django.test import SimpleTestCase, TransactionTestCase

from . import proofs
from .rectangle import Rectangle


class SignalTests(SimpleTestCase):
    def test_question_1_caller_waits_for_the_receiver(self):
        result = proofs.question_1(delay=0.2)
        self.assertEqual(
            result["events"],
            ["caller: before send()", "receiver started", "receiver finished", "caller: after send()"],
        )
        self.assertGreaterEqual(result["caller_waited"], 0.2)

    def test_question_2_receiver_runs_in_the_callers_thread(self):
        results = proofs.question_2()
        for ids in results.values():
            self.assertEqual(ids["caller"], ids["receiver"])
        self.assertNotEqual(results["current thread"]["caller"], results["worker thread"]["caller"])


# TransactionTestCase, because TestCase wraps every test in its own atomic() and would hide the autocommit case.
class TransactionTests(TransactionTestCase):
    def test_question_3_receivers_row_is_rolled_back_with_the_callers(self):
        result = proofs.question_3_rollback()
        self.assertEqual(result["inside"], {"orders": 1, "audit_logs": 1})
        self.assertEqual(result["after_rollback"], {"orders": 0, "audit_logs": 0})

    def test_question_3_without_atomic_there_is_no_shared_transaction(self):
        self.assertEqual(proofs.question_3_autocommit(), {"receiver_in_transaction": False, "orders": 1})


class RectangleTests(SimpleTestCase):
    def test_iterates_length_then_width(self):
        self.assertEqual(list(Rectangle(10, 5)), [{"length": 10}, {"width": 5}])

    def test_can_be_iterated_more_than_once(self):
        rectangle = Rectangle(10, 5)
        self.assertEqual(list(rectangle), list(rectangle))
