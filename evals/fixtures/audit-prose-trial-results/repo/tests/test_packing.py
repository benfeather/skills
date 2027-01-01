import unittest

from depot.packing import to_pack


class ToPack(unittest.TestCase):
    def test_leaves_out_the_packed(self):
        self.assertEqual(to_pack({"P1": True, "P2": False}), ["P2"])
