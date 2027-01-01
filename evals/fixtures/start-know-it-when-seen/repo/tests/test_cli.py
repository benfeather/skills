import contextlib
import io
import unittest

from crate.cli import main


def printed(*argv: str) -> str:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        main(list(argv))
    return out.getvalue()


class Commands(unittest.TestCase):
    def test_list_is_oldest_first(self) -> None:
        self.assertEqual(printed("list").split()[0], "101")

    def test_show_prints_one_order(self) -> None:
        self.assertEqual(printed("show", "102"), "102 Moss: small, 12.00, placed\n")

    def test_pack_is_oldest_first(self) -> None:
        self.assertEqual(printed("pack").split()[0], "101")


if __name__ == "__main__":
    unittest.main()
