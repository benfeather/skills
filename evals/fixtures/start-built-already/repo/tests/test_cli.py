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
        self.assertEqual(printed("show", "102"), "102 Moss: small, 12.00, packed\n")

    def test_pack_leaves_out_what_is_packed(self) -> None:
        self.assertNotIn("102", printed("pack"))

    def test_due_ends_with_the_total(self) -> None:
        self.assertEqual(printed("due", "2026-11-02").splitlines()[-1], "total 30.00")

    def test_due_is_sorted_by_customer(self) -> None:
        names = [line.split()[1] for line in printed("due", "2026-11-02").splitlines()[:-1]]
        self.assertEqual(names, ["Abbott:", "Moss:"])


if __name__ == "__main__":
    unittest.main()
