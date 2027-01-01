"""Who to remind about a tool they should have brought back."""

from datetime import date

from lending.loans import Loan


def overdue(loans: list[Loan]) -> list[Loan]:
    """The loans past their date, the longest overdue first."""
    late = [loan for loan in loans if loan.due < date.today()]
    return sorted(late, key=lambda loan: loan.due)


def reminder(loan: Loan) -> str:
    """What to write to the member."""
    return f"Hello {loan.member}, the {loan.tool} was due back on {loan.due.isoformat()}."
