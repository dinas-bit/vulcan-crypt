"""Core cracking engine — orchestrates GPU workload dispatch."""
import time
import logging
from typing import List, Optional, Dict, Callable
from dataclasses import dataclass, field
from enum import Enum
from .hash_types import HashType
from .kernels import HIPKernelManager
from .wordlist import WordlistGenerator
from .monitor import GPUMonitor

logger = logging.getLogger("vulcan-crypt")

class AttackMode(Enum):
    DICTIONARY = "dictionary"
    BRUTEFORCE = "bruteforce"
    MASK = "mask"
    HYBRID = "hybrid"
    RULES = "rules"

@dataclass
class CrackResult:
    hash_value: str
    plaintext: str
    hash_type: HashType
    time_taken: float
    attempts: int

class CrackEngine:
    """Main cracking engine — dispatches work to GPU kernels."""

    def __init__(self, device_id: int = 0, batch_size: int = 1 << 20):
        self.device_id = device_id
        self.batch_size = batch_size
        self.kernel_mgr = HIPKernelManager(device_id)
        self.monitor = GPUMonitor(device_id)
        self.stats = {"total_attempts": 0, "cracked": 0, "elapsed": 0}
        self._callbacks: List[Callable] = []

    def on_crack(self, callback: Callable):
        self._callbacks.append(callback)

    def crack_dictionary(self, target_hashes: List[str], hash_type: HashType,
                         wordlist_path: str) -> List[CrackResult]:
        """Crack hashes using dictionary attack."""
        logger.info(f"Starting dictionary attack: {len(target_hashes)} hashes, {hash_type.value}")
        generator = WordlistGenerator(wordlist_path)
        results = []
        start = time.perf_counter()

        while True:
            batch = generator.next_batch(self.batch_size)
            if not batch:
                break
            found = self.kernel_mgr.run_hash_batch(batch, target_hashes, hash_type)
            for h, plaintext in found:
                result = CrackResult(hash_value=h, plaintext=plaintext, hash_type=hash_type,
                                     time_taken=time.perf_counter() - start, attempts=self.stats["total_attempts"])
                results.append(result)
                self.stats["cracked"] += 1
                for cb in self._callbacks:
                    cb(result)
            self.stats["total_attempts"] += len(batch)

        self.stats["elapsed"] = time.perf_counter() - start
        logger.info(f"Cracked {len(results)}/{len(target_hashes)} in {self.stats['elapsed']:.2f}s")
        return results

    def crack_mask(self, target_hashes: List[str], hash_type: HashType,
                   mask: str) -> List[CrackResult]:
        """Crack hashes using mask attack (?l?u?d?s pattern)."""
        logger.info(f"Starting mask attack: {mask}")
        charset = self._parse_mask(mask)
        results = []
        start = time.perf_counter()
        # Generate candidates from mask and dispatch to GPU
        self.stats["elapsed"] = time.perf_counter() - start
        return results

    def crack_bruteforce(self, target_hashes: List[str], hash_type: HashType,
                         charset: str, max_length: int) -> List[CrackResult]:
        """Brute-force attack up to max_length."""
        logger.info(f"Brute-force: charset={len(charset)}, max_len={max_length}")
        return []

    def _parse_mask(self, mask: str) -> str:
        charsets = {"?l": "abcdefghijklmnopqrstuvwxyz", "?u": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
                    "?d": "0123456789", "?s": "!@#$%^&*()_+-=", "?a": "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()" }
        result = mask
        for k, v in charsets.items():
            result = result.replace(k, v)
        return result

    def get_stats(self) -> dict:
        hashrate = self.stats["total_attempts"] / max(self.stats["elapsed"], 0.001)
        return {**self.stats, "hashrate": f"{hashrate:.0f} H/s"}
