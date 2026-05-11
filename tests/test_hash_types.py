"""Tests for hash type detection."""
import pytest
from vulcan_crypt.hash_types import HashType, detect_hash_type, HASH_INFO

class TestHashTypes:
    def test_detect_md5(self):
        assert detect_hash_type("d41d8cd98f00b204e9800998ecf8427e") == HashType.MD5

    def test_detect_sha256(self):
        h = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        assert detect_hash_type(h) == HashType.SHA256

    def test_detect_bcrypt(self):
        h = "$2b$12$LJ3m4ys3Lg2mY2RwQqzqKu"
        assert detect_hash_type(h) == HashType.BCRYPT

    def test_hash_info_complete(self):
        for ht in HashType:
            assert ht in HASH_INFO
            assert "kernel" in HASH_INFO[ht]
            assert "speed_class" in HASH_INFO[ht]
