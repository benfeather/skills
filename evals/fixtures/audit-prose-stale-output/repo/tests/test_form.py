import unittest

from app.form import missing


class Missing(unittest.TestCase):
    def test_names_an_empty_field(self):
        self.assertIn("street", missing({"name": "Ada"}))
