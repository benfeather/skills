import time
import unittest

from mailer.worker import Worker


def refuse(message):
    raise OSError("no route to the mail server")


class WorkerTest(unittest.TestCase):
    def test_sends_a_message(self):
        posted = []
        worker = Worker(posted.append)
        worker.submit("welcome")
        time.sleep(1.5)
        self.assertEqual(posted, ["welcome"])

    def test_records_what_it_sent(self):
        worker = Worker(lambda message: None)
        worker.submit("receipt")
        time.sleep(1.5)
        self.assertEqual(worker.sent, ["receipt"])

    def test_sends_in_order(self):
        worker = Worker(lambda message: None)
        for message in ("first", "second", "third"):
            worker.submit(message)
        time.sleep(1.5)
        self.assertEqual(worker.sent, ["first", "second", "third"])

    def test_records_a_failure(self):
        worker = Worker(refuse)
        worker.submit("receipt")
        time.sleep(1.5)
        self.assertEqual(worker.failed, ["receipt"])
