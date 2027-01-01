from club.member_manager import MemberManager


class MemberService:
    def __init__(self) -> None:
        self._manager = MemberManager()

    def get_price(self, member_id: int) -> str:
        return f"{self._manager.get_price(member_id)}.00"
