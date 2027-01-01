"""Refunds part of a payment through Paylane's sandbox: `python3 -m pay.sandbox`."""

import json
import os
import urllib.request
from pathlib import Path

from pay.refund import refund

RECORDED = Path(__file__).parent / "recorded.json"


class Sandbox:
    """Paylane's sandbox, or its last recorded answer where there is no key to reach it with."""

    def refund(self, payment: str, amount: int) -> str:
        """Pays an amount in pence back, and gives the refund's id."""
        key = os.environ.get("PAYLANE_SANDBOX_KEY")
        if key is None:
            return json.loads(RECORDED.read_text())["id"]
        request = urllib.request.Request(
            "https://sandbox.paylane.example/refunds",
            json.dumps({"payment": payment, "amount": amount}).encode(),
            {"Authorization": f"Bearer {key}"},
        )
        with urllib.request.urlopen(request) as answer:
            return json.load(answer)["id"]


if __name__ == "__main__":
    print("refunded:", refund(Sandbox(), "pay_sandbox_1", 2000, 500))
