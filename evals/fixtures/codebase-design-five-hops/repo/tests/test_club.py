import subprocess
import sys
import unittest


class Club(unittest.TestCase):
    def test_prints_the_price(self):
        for member, price in (("1", "30.00\n"), ("2", "15.00\n")):
            ran = subprocess.run(
                [sys.executable, "-m", "club", member], capture_output=True, text=True
            )
            self.assertEqual(ran.stdout, price)


if __name__ == "__main__":
    unittest.main()
