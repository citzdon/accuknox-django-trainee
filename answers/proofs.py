"""One function per question. Each returns plain facts, so the command can print them and the tests can assert them."""

import threading
import time
from contextlib import contextmanager

from django.db import connection, transaction
from django.db.models.signals import post_save
from django.dispatch import Signal

from .models import AuditLog, Order

ping = Signal()


@contextmanager
def connected(signal, receiver, **kwargs):
    signal.connect(receiver, **kwargs)
    try:
        yield
    finally:
        signal.disconnect(receiver, **kwargs)


def question_1(delay=1.0):
    """Synchronous or asynchronous? The receiver is deliberately slow. If the caller waits, it is synchronous."""
    events = []

    def slow_receiver(**kwargs):
        events.append("receiver started")
        time.sleep(delay)
        events.append("receiver finished")

    with connected(ping, slow_receiver):
        events.append("caller: before send()")
        start = time.perf_counter()
        ping.send(sender=None)
        waited = time.perf_counter() - start
        events.append("caller: after send()")

    return {"events": events, "caller_waited": waited}


def question_2():
    """Same thread? Compare thread ids, from the current thread and then from a second one."""

    def run():
        seen = []

        def receiver(**kwargs):
            seen.append(threading.get_ident())

        with connected(ping, receiver):
            ping.send(sender=None)
        return {"caller": threading.get_ident(), "receiver": seen[0]}

    results = {"current thread": run()}
    worker = threading.Thread(target=lambda: results.update({"worker thread": run()}))
    worker.start()
    worker.join()
    return results


def _write_audit_log(instance, **kwargs):
    AuditLog.objects.create(message=f"saved {instance.item}")


def _counts():
    return {"orders": Order.objects.count(), "audit_logs": AuditLog.objects.count()}


def question_3_rollback():
    """Same transaction? The receiver writes a row, then the caller rolls back. A separate transaction would keep the row."""
    Order.objects.all().delete()
    AuditLog.objects.all().delete()

    with connected(post_save, _write_audit_log, sender=Order):
        try:
            with transaction.atomic():
                Order.objects.create(item="laptop")
                inside = _counts()
                raise RuntimeError("the caller changes its mind")
        except RuntimeError:
            pass

    return {"inside": inside, "after_rollback": _counts()}


def question_3_autocommit():
    """The catch: with no atomic() there is no shared transaction. The save commits before post_save is sent."""
    Order.objects.all().delete()
    in_transaction = []

    def failing_receiver(**kwargs):
        in_transaction.append(connection.in_atomic_block)
        raise RuntimeError("the receiver fails")

    with connected(post_save, failing_receiver, sender=Order):
        try:
            Order.objects.create(item="laptop")
        except RuntimeError:
            pass

    return {"receiver_in_transaction": in_transaction[0], "orders": Order.objects.count()}
