from club.member_repository import MemberRepository


class MemberManager:
    def __init__(self) -> None:
        self._repository = MemberRepository()

    def get_price(self, member_id: int) -> int:
        member = self._repository.get_member(member_id)
        return 15 if member["age"] < 18 else 30
