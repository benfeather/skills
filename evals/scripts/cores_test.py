"""Tests that the self-tests start no more at once than the cores they may use bear."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cores import free_cores, quota
from self_test import files_at_once, outcomes_at_once


class FreeCores(unittest.TestCase):
    """A machine of 16 cores, all idle, whose process may use them all."""

    def setUp(self) -> None:
        for name, value in (
            ("os.cpu_count", 16),
            ("cores._allowed", 16),
            ("os.getloadavg", (0.0, 0.0, 0.0)),
            ("cores.quota", float("inf")),
        ):
            patched = patch(name, return_value=value)
            patched.start()
            self.addCleanup(patched.stop)

    def test_all_of_an_idle_machines(self) -> None:
        self.assertEqual((outcomes_at_once(free_cores()), files_at_once(free_cores())), (12, 4))

    def test_as_few_as_before_where_affinity_quota_or_load_leaves_one(self) -> None:
        for name, value in (
            ("cores._allowed", 1),
            ("cores.quota", 1.0),
            ("os.getloadavg", (15.0, 0.0, 0.0)),
            ("os.getloadavg", (40.0, 0.0, 0.0)),
        ):
            with self.subTest(name, value=value), patch(name, return_value=value):
                self.assertEqual(
                    (outcomes_at_once(free_cores()), files_at_once(free_cores())), (3, 1)
                )


class Affinity(unittest.TestCase):
    @unittest.skipUnless(hasattr(os, "sched_setaffinity"), "no affinity on this system")
    def test_counts_only_the_cores_the_process_may_use(self) -> None:
        allowed = os.sched_getaffinity(0)
        self.addCleanup(os.sched_setaffinity, 0, allowed)
        os.sched_setaffinity(0, {min(allowed)})
        self.assertLessEqual(free_cores(), 1)


class Quota(unittest.TestCase):
    """A process in the cgroup /outer/inner."""

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.mount = Path(scratch.name)
        (self.mount / "outer/inner").mkdir(parents=True)
        self.own = self.mount / "own"
        self.own.write_text("0::/outer/inner\n")

    def quota(self) -> float:
        return quota(self.own, self.mount)

    def test_none_where_no_group_sets_one(self) -> None:
        (self.mount / "outer/inner/cpu.max").write_text("max 100000\n")
        self.assertEqual(self.quota(), float("inf"))

    def test_the_least_of_its_group_and_those_above(self) -> None:
        (self.mount / "outer/inner/cpu.max").write_text("400000 100000\n")
        (self.mount / "outer/cpu.max").write_text("150000 100000\n")
        self.assertEqual(self.quota(), 1.5)


if __name__ == "__main__":
    unittest.main()
