import sys

from club.member_controller import MemberController

if __name__ == "__main__":
    print(MemberController().get_price(int(sys.argv[1])))
