"""Configuration for vulcan-crypt."""
import os
import yaml
from typing import Dict, Any, Optional

DEFAULT_CONFIG = {
    "vulcan": {
        "device_id": 0,
        "batch_size": 1 << 20,  # 1M candidates per batch
        "threads_per_block": 256,
        "log_level": "info",
        "auto_detect_hash": True,
    },
    "attack": {
        "mode": "dictionary",
        "rules": ["lowercase", "capitalize", "append_digits"],
        "max_length": 8,
        "charset": "abcdefghijklmnopqrstuvwxyz0123456789",
    },
    "monitor": {
        "enabled": True,
        "interval_ms": 1000,
        "thermal_limit": 85,
        "power_limit_w": 350,
    },
    "output": {
        "format": "json",
        "save_cracked": True,
        "output_file": "cracked.txt",
    },
}

class Config:
    def __init__(self, path: Optional[str] = None):
        self.path = path or os.environ.get("VULCAN_CONFIG", "configs/default.yaml")
        self.data = DEFAULT_CONFIG.copy()

    def load(self) -> dict:
        if os.path.exists(self.path):
            with open(self.path) as f:
                user = yaml.safe_load(f) or {}
            self._merge(self.data, user)
        return self.data

    def get(self, key: str, default=None):
        keys = key.split(".")
        v = self.data
        for k in keys:
            if isinstance(v, dict) and k in v:
                v = v[k]
            else:
                return default
        return v

    def _merge(self, base, override):
        for k, v in override.items():
            if k in base and isinstance(base[k], dict) and isinstance(v, dict):
                self._merge(base[k], v)
            else:
                base[k] = v
