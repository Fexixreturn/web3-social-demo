"""In-memory store for the demo. ponytail: this is a Postgres/Redis boundary in prod —
kept in-process so the demo runs with zero infra."""
from collections import defaultdict

nonces: dict = {}                 # address -> nonce (single-use login challenge)
posts: list = []                  # {id, author, text, ts}
follows = defaultdict(set)        # address -> set(addresses they follow)
_seq = [0]


def next_id() -> int:
    _seq[0] += 1
    return _seq[0]
