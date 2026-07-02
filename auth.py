"""Minimal stateless session token (HMAC-signed) — no external JWT dep for a demo.
ponytail: swap SECRET for an env-loaded key + PyJWT/RS256 in production."""
import base64
import hashlib
import hmac
import json
import time

SECRET = b"demo-secret-change-me"


def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def _ub64(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def _sign(body: str) -> str:
    return _b64(hmac.new(SECRET, body.encode(), hashlib.sha256).digest())


def issue(address: str, ttl: int = 3600) -> str:
    body = _b64(json.dumps({"sub": address.lower(), "exp": int(time.time()) + ttl}).encode())
    return f"{body}.{_sign(body)}"


def verify(token: str):
    """Return the wallet address if the token is valid+unexpired, else None."""
    try:
        body, sig = token.split(".")
        if not hmac.compare_digest(sig, _sign(body)):
            return None
        payload = json.loads(_ub64(body))
        if payload["exp"] < time.time():
            return None
        return payload["sub"]
    except Exception:
        return None
