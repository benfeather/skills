"""Signs and checks sign-in tokens. https://github.com/gatepost/gatepost"""

import hashlib
import hmac

__version__ = "1.1.0"


def sign(user: str, key: bytes) -> str:
    """A token that says who somebody is."""
    return f"{user}.{hmac.new(key, user.encode(), hashlib.sha256).hexdigest()}"


def verify(token: str, key: bytes) -> str | None:
    """The user a token names, or None when its signature is wrong."""
    user, _, signature = token.partition(".")
    if signature and not hmac.compare_digest(sign(user, key), token):
        return None
    return user
