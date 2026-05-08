"""Vigenere cipher cracker using Kasiski examination."""
import string
import logging
from typing import List, Optional, Tuple
from .frequency import FrequencyAnalyzer
from .caesar import CaesarCracker

logger = logging.getLogger("vulcan-crypt.ciphers.vigenere")

class VigenereCracker:
    """Break Vigenere cipher using Kasiski + frequency analysis."""

    def __init__(self):
        self.freq_analyzer = FrequencyAnalyzer()
        self.caesar = CaesarCracker()

    def crack(self, ciphertext: str, max_key_length: int = 20) -> Tuple[str, str]:
        """Crack Vigenere cipher and return (key, plaintext)."""
        # Step 1: Estimate key length via Index of Coincidence
        key_length = self._estimate_key_length(ciphertext, max_key_length)
        logger.info(f"Estimated key length: {key_length}")

        # Step 2: Split into groups and crack each as Caesar
        key = []
        clean = [c for c in ciphertext if c.isalpha()]
        for i in range(key_length):
            group = clean[i::key_length]
            shift, _ = self.caesar.auto_crack("".join(group))
            key.append(chr((26 - shift) % 26 + ord("a")))

        key_str = "".join(key)
        plaintext = self._decrypt(ciphertext, key_str)
        logger.info(f"Key found: {key_str}")
        return key_str, plaintext

    def _estimate_key_length(self, text: str, max_len: int) -> int:
        """Estimate key length using Index of Coincidence."""
        clean = [c.lower() for c in text if c.isalpha()]
        best_len = 1
        best_ic = 0
        for kl in range(1, min(max_len + 1, len(clean) // 2)):
            groups = [clean[i::kl] for i in range(kl)]
            avg_ic = sum(self._ic(g) for g in groups) / kl
            if abs(avg_ic - 0.065) < abs(best_ic - 0.065):
                best_ic = avg_ic
                best_len = kl
        return best_len

    def _ic(self, text: list) -> float:
        """Calculate Index of Coincidence."""
        n = len(text)
        if n < 2: return 0
        freq = {}
        for c in text:
            freq[c] = freq.get(c, 0) + 1
        return sum(f * (f - 1) for f in freq.values()) / (n * (n - 1))

    def _decrypt(self, ciphertext: str, key: str) -> str:
        result = []
        ki = 0
        for c in ciphertext:
            if c.isalpha():
                base = ord("A") if c.isupper() else ord("a")
                shift = ord(key[ki % len(key)]) - ord("a")
                result.append(chr((ord(c) - base - shift) % 26 + base))
                ki += 1
            else:
                result.append(c)
        return "".join(result)
