"""GPU monitoring — hashrate, temperature, power, utilization."""
import time
import logging
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from collections import deque

logger = logging.getLogger("vulcan-crypt.monitor")

@dataclass
class GPUStats:
    timestamp: float
    hashrate: float      # H/s
    gpu_util: float      # %
    mem_util: float      # %
    temperature: float   # C
    power: float         # W
    fan_speed: float     # %

class GPUMonitor:
    """Monitor AMD GPU metrics during cracking sessions."""

    def __init__(self, device_id: int = 0, history_size: int = 1000):
        self.device_id = device_id
        self.history: deque = deque(maxlen=history_size)
        self._baseline: Optional[GPUStats] = None

    def get_current_stats(self) -> GPUStats:
        """Read current GPU stats via rocm-smi."""
        stats = GPUStats(
            timestamp=time.time(), hashrate=0, gpu_util=0,
            mem_util=0, temperature=0, power=0, fan_speed=0,
        )
        # In production: parse rocm-smi output
        try:
            import subprocess
            result = subprocess.run(
                ["rocm-smi", "--showuse", "--showtemp", "--showpower", "--json"],
                capture_output=True, text=True, timeout=5
            )
            # Parse JSON output
        except Exception:
            pass
        self.history.append(stats)
        return stats

    def set_baseline(self):
        self._baseline = self.get_current_stats()
        logger.info(f"Baseline set: {self._baseline}")

    def get_hashrate(self, window: int = 10) -> float:
        """Average hashrate over recent window."""
        if len(self.history) < 2:
            return 0
        recent = list(self.history)[-window:]
        return sum(s.hashrate for s in recent) / len(recent)

    def get_peak_stats(self) -> Dict:
        if not self.history:
            return {}
        return {
            "peak_hashrate": max(s.hashrate for s in self.history),
            "peak_temp": max(s.temperature for s in self.history),
            "peak_power": max(s.power for s in self.history),
        }

    def is_throttling(self) -> bool:
        """Check if GPU is thermal throttling."""
        if not self.history:
            return False
        latest = self.history[-1]
        return latest.temperature > 85 or latest.gpu_util < 50
