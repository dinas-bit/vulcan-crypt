"""Supported hash types and their properties."""
from enum import Enum
from typing import Optional

class HashType(Enum):
    MD5 = "md5"
    SHA1 = "sha1"
    SHA256 = "sha256"
    SHA512 = "sha512"
    BCRYPT = "bcrypt"
    SCRYPT = "scrypt"
    ARGON2 = "argon2"
    NTLM = "ntlm"
    LANMAN = "lanman"
    MYSQL = "mysql"
    SHA3_256 = "sha3-256"
    BLAKE2B = "blake2b"

# Hash type metadata
HASH_INFO = {
    HashType.MD5: {"length": 32, "kernel": "md5_kernel", "speed_class": "fast"},
    HashType.SHA1: {"length": 40, "kernel": "sha1_kernel", "speed_class": "fast"},
    HashType.SHA256: {"length": 64, "kernel": "sha256_kernel", "speed_class": "medium"},
    HashType.SHA512: {"length": 128, "kernel": "sha512_kernel", "speed_class": "medium"},
    HashType.BCRYPT: {"length": 60, "kernel": "bcrypt_kernel", "speed_class": "slow"},
    HashType.SCRYPT: {"length": 64, "kernel": "scrypt_kernel", "speed_class": "slow"},
    HashType.ARGON2: {"length": 96, "kernel": "argon2_kernel", "speed_class": "slow"},
    HashType.NTLM: {"length": 32, "kernel": "ntlm_kernel", "speed_class": "fast"},
    HashType.LANMAN: {"length": 32, "kernel": "lanman_kernel", "speed_class": "fast"},
    HashType.MYSQL: {"length": 16, "kernel": "mysql_kernel", "speed_class": "fast"},
    HashType.SHA3_256: {"length": 64, "kernel": "sha3_kernel", "speed_class": "medium"},
    HashType.BLAKE2B: {"length": 128, "kernel": "blake2b_kernel", "speed_class": "medium"},
}

def detect_hash_type(hash_str: str) -> Optional[HashType]:
    """Auto-detect hash type from hash string."""
    length = len(hash_str)
    if length == 32: return HashType.MD5
    if length == 40: return HashType.SHA1
    if length == 64: return HashType.SHA256
    if length == 128: return HashType.SHA512
    if length == 60 and hash_str.startswith("$2"): return HashType.BCRYPT
    if length == 64: return HashType.SHA256  # Could also be scrypt
    return None

def get_hash_length(ht: HashType) -> int:
    return HASH_INFO.get(ht, {}).get("length", 0)
