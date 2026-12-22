import threading
import time
from django.db import connection, transaction
from django.db.models.signals import post_save
from django.test import SimpleTestCase, TransactionTestCase
from .models import Entry
from .rectangle import Rectangle

class SignalTests(TransactionTestCase):
    def connect(self, receiver):
        post_save.connect(receiver, sender=Entry, weak=False)
        self.addCleanup(post_save.disconnect, receiver, sender=Entry)

    def test_synchronous_execution(self):
        events = []

        def receiver(sender, **kwargs):
            events.append('receiver started')
            time.sleep(1)
            events.append('receiver finished')

        self.connect(receiver)
        events.append('before save')
        start = time.monotonic()
        Entry.objects.create(name='caller')
        elapsed = time.monotonic() - start
        events.append('after save')
        # save() only returns after the receiver's 1s sleep has finished.
        self.assertGreaterEqual(elapsed, 1)
        self.assertEqual(events, ['before save', 'receiver started',
                                  'receiver finished', 'after save'])
        print('\nQ1:', events, f'save() took {elapsed:.2f}s')

    def test_same_thread(self):
        caller = threading.get_ident()
        receiver_threads = []

        def receiver(sender, **kwargs):
            receiver_threads.append(threading.get_ident())

        self.connect(receiver)
        Entry.objects.create(name='caller')
        self.assertEqual(receiver_threads, [caller])
        print('\nQ2: caller:', caller, 'receiver:', receiver_threads[0])

    def test_same_transaction(self):
        observed = []

        def receiver(sender, instance, **kwargs):
            if instance.name != 'caller':
                return
            observed.append(connection.in_atomic_block)
            Entry.objects.create(name='receiver')

        self.connect(receiver)
        with transaction.atomic():
            Entry.objects.create(name='caller')
            self.assertEqual(Entry.objects.count(), 2)
            transaction.set_rollback(True)
        # The caller's rollback also undid the receiver's write.
        self.assertEqual(observed, [True])
        self.assertEqual(Entry.objects.count(), 0)
        print('\nQ3: both writes rolled back')

class RectangleTests(SimpleTestCase):
    def test_iteration(self):
        rectangle = Rectangle(10, 5)
        expected = [{'length': 10}, {'width': 5}]
        self.assertEqual(list(rectangle), expected)
        self.assertEqual(list(rectangle), expected)
        print('\nRectangle:', list(rectangle))
