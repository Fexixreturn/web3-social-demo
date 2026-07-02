"""Web3 social platform — backend demo.

Pillars proven here (mapping to the role):
  - Wallet-based Web3 authentication (SIWE) — no passwords, the wallet is the identity.
  - Scalable service API — posts / follow / feed.
  - Real-time features — WebSocket broadcast of new posts.
  - Blockchain integration — token-gated content via on-chain balanceOf (web3.py).
"""
import time

from fastapi import FastAPI, Header, HTTPException, WebSocket, WebSocketDisconnect

import auth
import chain
import siwe
import store

app = FastAPI(title="Web3 Social Demo")
_ws_clients: list[WebSocket] = []


def _require_auth(authorization: str | None) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "missing bearer token")
    sub = auth.verify(authorization[7:])
    if not sub:
        raise HTTPException(401, "invalid or expired token")
    return sub


@app.get("/auth/nonce")
def get_nonce(address: str):
    """Step 1: client asks for a challenge to sign with their wallet."""
    nonce = siwe.new_nonce()
    store.nonces[address.lower()] = nonce
    return {"message": siwe.build_message(address, nonce)}


@app.post("/auth/verify")
def verify_signature(body: dict):
    """Step 2: client returns the signed challenge; we recover the address and issue a session."""
    address = (body.get("address") or "")
    nonce = store.nonces.get(address.lower())
    if not nonce:
        raise HTTPException(400, "request a nonce first")
    message = siwe.build_message(address, nonce)
    if not siwe.verify(address, message, body.get("signature") or ""):
        raise HTTPException(401, "signature does not match address")
    del store.nonces[address.lower()]           # single-use: block replay
    return {"token": auth.issue(address)}


@app.post("/posts")
async def create_post(body: dict, authorization: str = Header(None)):
    me = _require_auth(authorization)
    post = {"id": store.next_id(), "author": me,
            "text": (body.get("text") or "")[:500], "ts": int(time.time())}
    store.posts.append(post)
    for ws in list(_ws_clients):                # real-time fan-out
        try:
            await ws.send_json(post)
        except Exception:
            pass
    return post


@app.post("/follow/{address}")
def follow(address: str, authorization: str = Header(None)):
    me = _require_auth(authorization)
    store.follows[me].add(address.lower())
    return {"following": sorted(store.follows[me])}


@app.get("/feed")
def feed(authorization: str = Header(None)):
    me = _require_auth(authorization)
    circle = store.follows[me] | {me}
    return [p for p in store.posts if p["author"] in circle]


@app.get("/gate")
def token_gate(rpc_url: str, token: str, authorization: str = Header(None)):
    """Token-gated check: does the logged-in wallet hold the gating token on-chain?"""
    me = _require_auth(authorization)
    return {"address": me, "token": token, "unlocked": chain.holds_token(rpc_url, token, me)}


@app.websocket("/ws")
async def ws_feed(websocket: WebSocket):
    await websocket.accept()
    _ws_clients.append(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        if websocket in _ws_clients:
            _ws_clients.remove(websocket)
