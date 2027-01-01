import unittest

from packages.billing import issue


class Issue(unittest.TestCase):
    def test_never_repeats(self):
        self.assertNotEqual(issue(), issue())
