import unittest

from shop.add import add
from shop.badge import badge
from shop.checkout import checkout
from shop.merge import merge


class Shop(unittest.TestCase):
    def test_from_guest_to_order(self):
        store: dict[str, str] = {}
        add(store, "guest", "mug")
        add(store, "guest", "mug")
        add(store, "ana", "vase")
        merge(store, "guest", "ana")
        self.assertEqual(badge(store, "ana"), 3)
        self.assertEqual(checkout(store, "ana"), [("vase", 1), ("mug", 2)])
        self.assertEqual(badge(store, "ana"), 0)


if __name__ == "__main__":
    unittest.main()
