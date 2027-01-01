import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from notes.cli import main


class Notes(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        place = mock.patch.dict(os.environ, NOTES=str(Path(folder.name) / "notes.json"))
        place.start()
        self.addCleanup(place.stop)

    def printed(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            main(list(argv))
        return out.getvalue().splitlines()

    def test_list(self):
        main(["add", "milk"])
        main(["add", "Bread"])
        self.assertEqual(self.printed("list"), ["Bread", "milk"])

    def test_search(self):
        main(["add", "Bread"])
        self.assertEqual(self.printed("search", "bread"), ["Bread"])

    def test_delete(self):
        main(["add", "milk"])
        main(["delete", "milk"])
        self.assertEqual(self.printed("list"), [])
