import subprocess
import sys
import unittest


class Members(unittest.TestCase):
    def test_lists_them(self) -> None:
        command = [sys.executable, "-m", "club", "members"]
        listed = subprocess.run(command, check=True, capture_output=True, text=True).stdout
        self.assertEqual(listed.splitlines()[0], "Ada since 2019")
