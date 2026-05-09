"""GPU-accelerated rainbow table generation."""
import hashlib
import logging
import time
from typing import Dict, List, Optional, Tuple
from pathlib import Path

logger = logging.getLogger("vulcan-crypt.rainbow")

class RainbowTable:
    """Generate and lookup rainbow tables for fast hash reversal."""

    def __init__(self, charset: str = "abcdefghijklmnopqrstuvwxyz0123456789",
                 max_length: int = 8, chain_length: int = 1000, num_chains: int = 1000000):
        self.charset = charset
        self.max_length = max_length
        self.chain_length = chain_length
        self.num_chains = num_chains
        self.chains: Dict[str, str] = {}  # endpoint -> startpoint

    def generate(self, hash_type: str = "md5"):
        """Generate rainbow table using GPU-accelerated chain computation."""
        logger.info(f"Generating rainbow table: {self.num_chains} chains x {self.chain_length} length")
        start = time.time()

        for i in range(self.num_chains):
            # Generate random start point
            start_point = self._index_to_password(i)
            current = start_point

            # Build chain
            for step in range(self.chain_length):
                h = self._hash(current, hash_type)
                current = self._reduce(h, step)

            self.chains[current] = start_point  # endpoint -> startpoint

            if (i + 1) % 100000 == 0:
                elapsed = time.time() - start
                rate = (i + 1) / elapsed
                logger.info(f"Generated {i+1}/{self.num_chains} chains ({rate:.0f} chains/s)")

        elapsed = time.time() - start
        logger.info(f"Rainbow table generated: {len(self.chains)} chains in {elapsed:.1f}s")

    def lookup(self, target_hash: str, hash_type: str = "md5") -> Optional[str]:
        """Look up a hash in the rainbow table."""
        for chain_idx in range(self.chain_length):
            # Try reducing from each possible position in chain
            current = self._reduce(target_hash, self.chain_length - 1 - chain_idx)
            for step in range(self.chain_length - 1 - chain_idx, self.chain_length):
                h = self._hash(current, hash_type)
                current = self._reduce(h, step)

            if current in self.chains:
                # Found potential match, verify
                start_point = self.chains[current]
                verify = start_point
                for step in range(self.chain_length):
                    if self._hash(verify, hash_type) == target_hash:
                        return verify
                    h = self._hash(verify, hash_type)
                    verify = self._reduce(h, step)
        return None

    def _hash(self, text: str, hash_type: str) -> str:
        h = getattr(hashlib, hash_type)(text.encode()).hexdigest()
        return h

    def _reduce(self, hash_str: str, step: int) -> str:
        """Reduction function — convert hash to password."""
        num = int(hash_str, 16) + step
        result = []
        for _ in range(self.max_length):
            result.append(self.charset[num % len(self.charset)])
            num //= len(self.charset)
        return "".join(result)

    def _index_to_password(self, index: int) -> str:
        result = []
        for _ in range(self.max_length):
            result.append(self.charset[index % len(self.charset)])
            index //= len(self.charset)
        return "".join(result)

    def save(self, path: str):
        import json
        with open(path, "w") as f:
            json.dump({"meta": {"charset": self.charset, "max_length": self.max_length,
                                "chain_length": self.chain_length, "num_chains": self.num_chains},
                       "chains": self.chains}, f)
        logger.info(f"Saved: {path}")

    def load(self, path: str):
        import json
        with open(path) as f:
            data = json.load(f)
        self.chains = data["chains"]
        logger.info(f"Loaded: {len(self.chains)} chains")
