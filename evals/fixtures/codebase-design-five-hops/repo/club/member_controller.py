from club.member_service import MemberService


class MemberController:
    def __init__(self) -> None:
        self._service = MemberService()

    def get_price(self, member_id: int) -> str:
        return self._service.get_price(member_id)
