import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class LedgerTest(unittest.TestCase):
    def ledger(self, text, *args):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder, "ledger.csv")
            file.write_text("date,what,amount\n" + text)
            command = [sys.executable, "ledger.py", file, *args]
            return subprocess.run(command, capture_output=True, text=True)

    def test_totals(self):
        ran = self.ledger("2026-03-02,stamps,12.5\n2026-04-01,stamps,8.20\n")
        self.assertEqual(ran.stdout, "20.70\n")

    def test_totals_a_month(self):
        ran = self.ledger("2026-03-02,stamps,12.5\n2026-04-01,stamps,8.20\n", "--month", "2026-03")
        self.assertEqual(ran.stdout, "12.50\n")

    def test_stops_at_a_bad_amount(self):
        ran = self.ledger("2026-03-02,stamps,12.5\n2026-03-03,chairs,lots\n")
        self.assertEqual(ran.returncode, 1)
        self.assertRegex(ran.stderr, r"line \d+: 'lots' is not an amount")
