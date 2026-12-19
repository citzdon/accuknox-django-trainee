from django.core.management.base import BaseCommand

from answers import proofs
from answers.rectangle import Rectangle


class Command(BaseCommand):
    help = "Runs the proof for every question and prints what happened."

    def handle(self, *args, **options):
        say = self.stdout.write

        say("Question 1: are signals synchronous or asynchronous by default?")
        result = proofs.question_1()
        for event in result["events"]:
            say(f"  {event}")
        say(f"  The caller was blocked for {result['caller_waited']:.2f}s, so they are SYNCHRONOUS.")

        say("\nQuestion 2: do signals run in the same thread as the caller?")
        for name, ids in proofs.question_2().items():
            say(f"  {name}: caller {ids['caller']}, receiver {ids['receiver']}, same: {ids['caller'] == ids['receiver']}")
        say("  The receiver follows the caller into whichever thread it is in, so YES.")

        say("\nQuestion 3: do signals run in the same database transaction as the caller?")
        result = proofs.question_3_rollback()
        say(f"  Inside the caller's atomic():  {result['inside']}")
        say(f"  After the caller rolled back:  {result['after_rollback']}")
        say("  The receiver's row vanished with the caller's, so YES, they share the caller's transaction.")
        result = proofs.question_3_autocommit()
        say(f"  Without atomic(): receiver in a transaction: {result['receiver_in_transaction']}, "
            f"orders kept after the receiver failed: {result['orders']}")
        say("  So the caller must open a transaction for there to be one to share.")

        say("\nCustom class: Rectangle(length=10, width=5)")
        for side in Rectangle(length=10, width=5):
            say(f"  {side}")
