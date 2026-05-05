"""Wordlist loader and rule-based generator."""
import logging
from typing import List, Iterator, Optional
from pathlib import Path

logger = logging.getLogger("vulcan-crypt.wordlist")

class WordlistGenerator:
    """Load and generate wordlist candidates."""

    def __init__(self, path: str, encoding: str = "utf-8", errors: str = "ignore"):
        self.path = Path(path)
        self.encoding = encoding
        self.errors = errors
        self._count = None
        if not self.path.exists():
            raise FileNotFoundError(f"Wordlist not found: {path}")

    def count(self) -> int:
        if self._count is None:
            with open(self.path, "rb") as f:
                self._count = sum(1 for _ in f)
        return self._count

    def next_batch(self, batch_size: int) -> List[str]:
        """Read next batch of words from file."""
        if not hasattr(self, "_file"):
            self._file = open(self.path, "r", encoding=self.encoding, errors=self.errors)
            self._lines_iter = iter(self._file)

        batch = []
        for _ in range(batch_size):
            try:
                line = next(self._lines_iter).strip()
                if line:
                    batch.append(line)
            except StopIteration:
                break
        return batch

    def reset(self):
        if hasattr(self, "_file"):
            self._file.close()
            del self._file
            del self._lines_iter

    def __del__(self):
        self.reset()


class RuleEngine:
    """Apply transformation rules to wordlist candidates."""

    RULES = {
        "lowercase": lambda w: w.lower(),
        "uppercase": lambda w: w.upper(),
        "capitalize": lambda w: w.capitalize(),
        "toggle": lambda w: w.swapcase(),
        "reverse": lambda w: w[::-1],
        "double": lambda w: w + w,
        "append_digits": lambda w: [w + str(i) for i in range(100)],
        "prepend_digits": lambda w: [str(i) + w for i in range(100)],
        "leet": lambda w: w.replace("a", "@").replace("e", "3").replace("i", "1").replace("o", "0").replace("s", "$"),
    }

    def __init__(self, rules: List[str] = None):
        self.rules = rules or ["lowercase", "capitalize", "append_digits"]

    def apply(self, word: str) -> List[str]:
        """Apply all rules to a word."""
        results = [word]
        for rule_name in self.rules:
            rule_fn = self.RULES.get(rule_name)
            if rule_fn:
                transformed = rule_fn(word)
                if isinstance(transformed, list):
                    results.extend(transformed)
                else:
                    results.append(transformed)
        return results

    def apply_batch(self, words: List[str]) -> List[str]:
        """Apply rules to a batch of words."""
        results = []
        for word in words:
            results.extend(self.apply(word))
        return results
