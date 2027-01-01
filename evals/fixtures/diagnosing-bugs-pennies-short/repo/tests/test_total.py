import unittest

from basket.total import total


class Total(unittest.TestCase):
    def test_discounts_the_goods_and_not_the_delivery(self):
        lines = [{"item": "mug", "pence": 1000, "quantity": 2}]
        order = {"lines": lines, "discount_percent": 10, "delivery_pence": 300}
        self.assertEqual(total(order), 2100)


if __name__ == "__main__":
    unittest.main()
