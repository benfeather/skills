import unittest

from web import labels


class Labels(unittest.TestCase):
    def test_every_label_fits_its_button(self):
        words = [value for name, value in vars(labels).items() if name.isupper()]
        self.assertTrue(words)
        for word in words:
            self.assertLessEqual(len(word), 16)
