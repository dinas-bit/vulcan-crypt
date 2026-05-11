"""Tests for wordlist generator."""
import pytest
import tempfile
import os
from vulcan_crypt.wordlist import WordlistGenerator, RuleEngine

class TestWordlistGenerator:
    def test_count(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("password\n123456\nhello\n")
            path = f.name
        gen = WordlistGenerator(path)
        assert gen.count() == 3
        os.unlink(path)

    def test_next_batch(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("alpha\nbeta\ngamma\ndelta\n")
            path = f.name
        gen = WordlistGenerator(path)
        batch = gen.next_batch(2)
        assert len(batch) == 2
        assert batch[0] == "alpha"
        os.unlink(path)

class TestRuleEngine:
    def test_capitalize(self):
        engine = RuleEngine(rules=["capitalize"])
        results = engine.apply("hello")
        assert "Hello" in results

    def test_leet(self):
        engine = RuleEngine(rules=["leet"])
        results = engine.apply("password")
        assert any("p@ssword" in r for r in results)
