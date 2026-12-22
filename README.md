# Django Signals and Python Rectangle

Use Python 3.10 for compatibility with Django 3.2. This legacy Django version is pinned to match the assignment, not for production deployment.

    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python manage.py test -v 2

On Windows activate with `.venv\Scripts\activate`.

## Explanations
1. Signals run synchronously. The test connects a post_save receiver that sleeps for 1 second. Entry.objects.create() takes at least 1 second to return, and the receiver's events are logged before 'after save'.
2. Signals run in the caller's thread. The post_save receiver records threading.get_ident(), and it matches the caller's thread ID.
3. The transaction test uses TransactionTestCase to avoid the implicit transaction of TestCase. Inside transaction.atomic, the caller saves an Entry and its post_save receiver saves a second one. The receiver sees connection.in_atomic_block as True, and rolling back the caller's transaction removes both rows. Signals do not create a transaction themselves; in autocommit mode writes may commit separately. Other database connections and deferred callbacks are not covered by the same-transaction guarantee.
4. Rectangle implements __iter__ as a generator, yielding length and width dictionaries in order. Each iteration creates a fresh generator.

All demonstrations are in demonstrations/tests.py. Rectangle is in demonstrations/rectangle.py. The tests use SQLite and require no external database or server.
