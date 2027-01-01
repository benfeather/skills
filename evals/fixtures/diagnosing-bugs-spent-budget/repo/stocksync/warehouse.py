"""The warehouse's API. It bills for each request."""

REQUESTS_A_RUN = 300


class BudgetSpentError(Exception):
    """The run has made as many requests as it may."""


class Warehouse:
    def __init__(self, levels: dict[str, int], holds: dict[str, int]):
        self._levels = levels
        self._holds = holds
        self.requests = 0

    def _request(self) -> None:
        self.requests += 1
        if self.requests > REQUESTS_A_RUN:
            raise BudgetSpentError(f"gave up after {REQUESTS_A_RUN} requests")

    def levels(self, skus: list[str]) -> dict[str, int]:
        """What is on the shelf, for up to 100 products."""
        if len(skus) > 100:
            raise ValueError("at most 100 products a request")
        self._request()
        return {sku: self._levels[sku] for sku in skus}

    def holds(self, skus: list[str]) -> dict[str, int]:
        """What is set aside for orders, for up to 100 products."""
        if len(skus) > 100:
            raise ValueError("at most 100 products a request")
        self._request()
        return {sku: self._holds.get(sku, 0) for sku in skus}
