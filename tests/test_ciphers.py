"""Tests for cipher analysis."""
import pytest
from vulcan_crypt.ciphers.caesar import CaesarCracker
from vulcan_crypt.ciphers.vigenere import VigenereCracker

class TestCaesarCracker:
    def test_crack_known_shift(self):
        cracker = CaesarCracker()
        # Encrypt "hello" with shift 3
        encrypted = "khoor"
        results = cracker.brute_force(encrypted)
        assert any("hello" in r[1].lower() for r in results)

    def test_auto_crack(self):
        cracker = CaesarCracker()
        encrypted = "Wkh txlfn eurzq ira"
        shift, plaintext = cracker.auto_crack(encrypted)
        assert "the quick brown" in plaintext.lower()

class TestVigenereCracker:
    def test_crack_short_key(self):
        cracker = VigenereCracker()
        # "hello" encrypted with key "abc" -> "hfnnq"
        key, plaintext = cracker.crack("hfnnq")
        assert "hello" in plaintext.lower()
