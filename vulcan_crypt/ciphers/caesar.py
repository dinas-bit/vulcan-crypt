"""Caesar cipher brute-force cracker."""
import string
import logging
from typing import List, Tuple
from .frequency import FrequencyAnalyzer

logger = logging.getLogger("vulcan-crypt.ciphers.caesar")

class CaesarCracker:
    """Brute-force and frequency-based Caesar cipher cracking."""

    def __init__(self):
        self.analyzer = FrequencyAnalyzer()

    def brute_force(self, ciphertext: str) -> List[Tuple[int, str]]:
        """Try all 26 shifts and return results."""
        results = []
        for shift in range(26):
            decrypted = self._shift(ciphertext, shift)
            score = self._score_english(decrypted)
            results.append((shift, decrypted, score))
        results.sort(key=lambda x: -x[2])
        return [(r[0], r[1]) for r in results[:5]]

    def _shift(self, text: str, shift: int) -> str:
        result = []
        for c in text:
            if c.isalpha():
                base = ord("A") if c.isupper() else ord("a")
                result.append(chr((ord(c) - base - shift) % 26 + base))
            else:
                result.append(c)
        return "".join(result)

    def _score_english(self, text: str) -> float:
        """Score text based on English letter frequency correlation."""
        freq = self.analyzer.analyze(text)
        if not freq:
            return 0
        return -self.analyzer.chi_squared(freq)  # Lower chi2 = better

    def auto_crack(self, ciphertext: str) -> Tuple[int, str]:
        """Automatically find the most likely shift."""
        results = self.brute_force(ciphertext)
        return results[0] if results else (0, ciphertext)
