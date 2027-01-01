MEMBERS = {1: {"name": "Ana", "age": 34}, 2: {"name": "Bo", "age": 15}}


class MemberRepository:
    def get_member(self, member_id: int) -> dict:
        return MEMBERS[member_id]
