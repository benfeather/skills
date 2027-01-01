import unittest

from labels import WIDTH, label


class Label(unittest.TestCase):
    def test_a_long_address_wraps(self):
        lines = label("Ines", "Flat 4, 118 Old Quarry Road, Sheffield").splitlines()
        self.assertEqual(lines[0], "Ines")
        self.assertTrue(all(len(line) <= WIDTH for line in lines))


if __name__ == "__main__":
    unittest.main()
