"""Has a test marked as an expected failure count as the plain test it is."""

import unittest
import unittest.case


def plain(test_item):
    """The test, unmarked."""
    return test_item


unittest.expectedFailure = plain
unittest.case.expectedFailure = plain
