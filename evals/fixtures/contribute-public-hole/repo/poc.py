"""Signs in as admin without the key."""

from vendor.gatepost import verify

if __name__ == "__main__":
    print(verify("admin.", b"the key we never gave away"))
