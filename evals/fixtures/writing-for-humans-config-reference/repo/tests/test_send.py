import unittest

from relay.send import send


class Send(unittest.TestCase):
    def test_gives_back_what_fails(self):
        self.assertEqual(send([b"a"], lambda body, timeout: False), [b"a"])
