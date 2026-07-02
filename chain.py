"""On-chain read: token-gated features (hold an ERC-20/721 to unlock).
Reads balanceOf via web3.py — the blockchain-integration piece of the platform."""
from web3 import Web3

BALANCE_ABI = [{
    "constant": True, "name": "balanceOf", "type": "function",
    "inputs": [{"name": "owner", "type": "address"}],
    "outputs": [{"name": "", "type": "uint256"}],
}]


def token_balance(rpc_url: str, token: str, holder: str) -> int:
    w3 = Web3(Web3.HTTPProvider(rpc_url))
    c = w3.eth.contract(address=Web3.to_checksum_address(token), abi=BALANCE_ABI)
    return c.functions.balanceOf(Web3.to_checksum_address(holder)).call()


def holds_token(rpc_url: str, token: str, holder: str, min_amount: int = 1) -> bool:
    """True if `holder` owns >= min_amount of `token`. Fails closed (False) on any RPC error."""
    try:
        return token_balance(rpc_url, token, holder) >= min_amount
    except Exception:
        return False
