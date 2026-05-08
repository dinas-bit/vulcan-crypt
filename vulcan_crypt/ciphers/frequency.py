"""Frequency analysis for classical ciphers."""
import string
import logging
from typing import Dict, List, Tuple
from collections import Counter

logger = logging.getLogger("vulcan-crypt.ciphers.frequency")

# English letter frequency (ETAOIN...)
ENGLISH_FREQ = {
    "a": 0.0817, "b": 0.0150, "c": 0.0278, "d": 0.0425, "e": 0.1270,
    "f": 0.0223, "g": 0.0202, "h": 0.0609, "i": 0.0697, "j": 0.0015,
    "k": 0.0077, "l": 0.0403, "m": 0.0241, "n": 0.0675, "o": 0.0751,
    "p": 0.0193, "q": 0.0010, "r": 0.0599, "s": 0.0633, "t": 0.0906,
    "u": 0.0276, "v": 0.0098, "w": 0.0236, "x": 0.0015, "y": 0.0197,
    "z": 0.0007,
}

class FrequencyAnalyzer:
    """Analyze letter frequency to break substitution ciphers."""

    def __init__(self):
        self.english = ENGLISH_FREQ

    def analyze(self, ciphertext: str) -> Dict[str, float]:
        """Calculate letter frequency in ciphertext."""
        letters = [c.lower() for c in ciphertext if c.isalpha()]
        total = len(letters)
        if total == 0:
            return {}
        freq = Counter(letters)
        return {k: v / total for k, v in sorted(freq.items())}

    def chi_squared(self, observed: Dict[str, float]) -> float:
        """Chi-squared test against English frequency."""
        chi2 = 0
        for letter in string.ascii_lowercase:
            obs = observed.get(letter, 0)
            exp = self.english.get(letter, 0.001)
            chi2 += (obs - exp) ** 2 / exp
        return chi2

    def suggest_substitution(self, ciphertext: str) -> Dict[str, str]:
        """Suggest letter substitution mapping."""
        freq = self.analyze(ciphertext)
        sorted_obs = sorted(freq.items(), key=lambda x: -x[1])
        sorted_exp = sorted(self.english.items(), key=lambda x: -x[1])
        mapping = {}
        for i, (obs_letter, _) in enumerate(sorted_obs):
            if i < len(sorted_exp):
                mapping[obs_letter] = sorted_exp[i][0]
        return mapping
