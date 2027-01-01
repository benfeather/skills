"""Tests the surroundings the self-tests are sealed in."""

import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from sealed import seal, settle


class Sealed(unittest.TestCase):
    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        environment = patch.dict(os.environ)
        environment.start()
        self.addCleanup(setattr, tempfile, "tempdir", tempfile.tempdir)
        self.addCleanup(environment.stop)
        self.scratch = Path(scratch.name)

    def test_keeps_none_of_the_callers_variables(self) -> None:
        os.environ |= {"GIT_DIR": "/nowhere", "PYTHONPATH": "/nowhere", "NODE_OPTIONS": "--bad"}
        seal(self.scratch)
        self.assertEqual({"GIT_DIR", "PYTHONPATH", "NODE_OPTIONS"} & os.environ.keys(), set())
        self.assertEqual(Path.home(), self.scratch / "home")

    @unittest.skipUnless(shutil.which("gdformat"), "the gate shell has no gdformat")
    def test_gdformats_cache_is_there_before_several_start(self) -> None:
        seal(self.scratch)
        settle()
        made = list((self.scratch / "home").rglob("gdtoolkit/*/*.pickle"))
        self.assertNotEqual(made, [])


if __name__ == "__main__":
    unittest.main()
