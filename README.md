# AccuKnox Django Trainee assignment

Biswajit Singh

## Run it

```
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py prove          # runs every proof and prints what happened
python manage.py test           # asserts the same facts
```

The proofs are in [answers/proofs.py](answers/proofs.py), one function per question.

## Question 1: are signals synchronous or asynchronous by default?

**Synchronous.** `send()` calls each receiver and waits for it.

The receiver sleeps for a second. If signals were asynchronous, the caller would carry on and print first. It doesn't:

```
caller: before send()
receiver started
receiver finished
caller: after send()
The caller was blocked for 1.00s
```

## Question 2: do signals run in the same thread as the caller?

**Yes.** The thread id inside the receiver matches the caller's.

One match could just mean that receivers always use the main thread, so I send the signal again from a second thread. The receiver follows it there:

```
current thread: caller 8432640448, receiver 8432640448, same: True
worker thread: caller 6179270656, receiver 6179270656, same: True
```

The exception is a receiver written with `async def`. `send()` runs those through `async_to_sync`, which used a different thread when I tried it.

## Question 3: do signals run in the same database transaction as the caller?

**Yes, if the caller has a transaction open.** The receiver uses the same database connection, so it is inside the same transaction.

A `post_save` receiver writes a row to another table, then the caller rolls back. If the receiver had its own transaction, its row would survive. It doesn't:

```
Inside the caller's atomic():  {'orders': 1, 'audit_logs': 1}
After the caller rolled back:  {'orders': 0, 'audit_logs': 0}
```

The catch is that Django is in autocommit mode by default. Without `atomic()`, a plain `save()` has already committed by the time `post_save` is sent, so there is no transaction left to share. If the receiver then fails, the saved row stays:

```
Without atomic(): receiver in a transaction: False, orders kept after the receiver failed: 1
```

So if a save and its receiver must succeed or fail together, the caller has to wrap them in `transaction.atomic()`.

## Custom class: Rectangle

[answers/rectangle.py](answers/rectangle.py). `__iter__` is a generator, so every loop starts again from the length:

```python
for side in Rectangle(length=10, width=5):
    print(side)

# {'length': 10}
# {'width': 5}
```
