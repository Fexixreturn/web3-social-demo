"""Runnable proof the Web3-auth + social flow works end to end.
Signs the SIWE challenge with a real local key (eth_account) — same crypto a wallet uses."""
from eth_account import Account
from eth_account.messages import encode_defunct
from fastapi.testclient import TestClient

import app as A

client = TestClient(A.app)


def _login(acct) -> str:
    msg = client.get("/auth/nonce", params={"address": acct.address}).json()["message"]
    sig = Account.sign_message(encode_defunct(text=msg), acct.key).signature.hex()
    r = client.post("/auth/verify", json={"address": acct.address, "signature": sig})
    assert r.status_code == 200, r.text
    return r.json()["token"]


def test_siwe_login_then_follow_and_feed():
    alice, bob = Account.create(), Account.create()
    ta, tb = _login(alice), _login(bob)

    r = client.post("/posts", json={"text": "gm web3"}, headers={"Authorization": f"Bearer {tb}"})
    assert r.status_code == 200

    client.post(f"/follow/{bob.address}", headers={"Authorization": f"Bearer {ta}"})
    feed = client.get("/feed", headers={"Authorization": f"Bearer {ta}"}).json()
    assert any(p["text"] == "gm web3" and p["author"] == bob.address.lower() for p in feed)


def test_bad_signature_rejected():
    alice = Account.create()
    client.get("/auth/nonce", params={"address": alice.address})
    r = client.post("/auth/verify",
                    json={"address": alice.address, "signature": "0x" + "11" * 65})
    assert r.status_code == 401


def test_nonce_is_single_use():
    a = Account.create()
    msg = client.get("/auth/nonce", params={"address": a.address}).json()["message"]
    sig = Account.sign_message(encode_defunct(text=msg), a.key).signature.hex()
    assert client.post("/auth/verify", json={"address": a.address, "signature": sig}).status_code == 200
    # replaying the same signature fails — nonce was consumed
    assert client.post("/auth/verify", json={"address": a.address, "signature": sig}).status_code == 400


def test_unauthenticated_blocked():
    assert client.get("/feed").status_code == 401
    assert client.post("/posts", json={"text": "x"}).status_code == 401
