"""Sign-In-With-Ethereum: build a human-readable challenge, verify the wallet signature.
No password, no email — the wallet IS the identity (Web3 auth)."""
import secrets
import time

from eth_account import Account
from eth_account.messages import encode_defunct

DOMAIN = "web3social.demo"


def new_nonce() -> str:
    return secrets.token_hex(16)


def build_message(address: str, nonce: str) -> str:
    """SIWE-style message the wallet signs. Nonce binds the signature to one login."""
    return (
        f"{DOMAIN} wants you to sign in with your Ethereum account:\n"
        f"{address}\n\n"
        f"Sign in to Web3 Social.\n\n"
        f"Nonce: {nonce}\n"
        f"Issued At: {int(time.time())}"
    )


def recover(message: str, signature: str) -> str:
    if isinstance(signature, str) and not signature.startswith("0x"):
        signature = "0x" + signature
    return Account.recover_message(encode_defunct(text=message), signature=signature)


def verify(address: str, message: str, signature: str) -> bool:
    try:
        return recover(message, signature).lower() == address.lower()
    except Exception:
        return False
