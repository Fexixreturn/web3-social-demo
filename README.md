# Web3 Social — backend demo

A compact, runnable backend for a **Web3 social platform**: wallet-based login, a social
graph (posts / follow / feed), real-time delivery, and on-chain token-gating. Built as a
focused proof of the stack — no passwords, no email, the wallet is the identity.

## What maps to what

| Platform requirement | Where it lives |
|---|---|
| Web3 authentication (wallets) | `siwe.py` + `POST /auth/nonce` → `POST /auth/verify` — Sign-In-With-Ethereum: recover the signer from a signed nonce, issue a session token. Nonce is single-use (replay-safe). |
| Scalable service APIs | `app.py` — `POST /posts`, `POST /follow/{address}`, `GET /feed` over a clean social graph. |
| Real-time features | `WS /ws` — new posts fan out to connected clients instantly. |
| Blockchain integration | `chain.py` + `GET /gate` — token-gated content via on-chain `balanceOf` (web3.py), fails closed on RPC error. |
| Sessions | `auth.py` — stateless HMAC-signed token (JWT-shaped), zero infra for the demo. |

## Run

```bash
pip install -r requirements.txt
uvicorn app:app --reload        # http://127.0.0.1:8000/docs
pytest -q                       # 4 tests: SIWE login, follow+feed, nonce replay, auth gate
```

## Auth flow (SIWE)

1. `GET /auth/nonce?address=0x..` → returns a human-readable message to sign.
2. Wallet signs it; client sends `{address, signature}` to `POST /auth/verify`.
3. Server recovers the address from the signature — if it matches, issues a bearer token.
   The nonce is consumed, so the same signature can't be replayed.

## Notes (deliberate scope)

- In-memory store (`store.py`) stands in for Postgres/Redis so the demo runs with zero infra —
  the module boundary is where a real DB slots in.
- HMAC session token keeps the demo dependency-free; production swaps in RS256/JWT with a
  key from env. Both marked in-code.
- Token-gate reads real chain state via web3.py; point `rpc_url` at any node to try it live.

Built to demonstrate the exact backend + Web3-auth + real-time + on-chain integration the role calls for.
