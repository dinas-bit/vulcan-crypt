"""Prometheus metrics for vulcan-crypt."""
import time
from typing import Dict

class MetricsCollector:
    def __init__(self):
        self.counters: Dict[str, int] = {}
        self.gauges: Dict[str, float] = {}
        self.histograms: Dict[str, list] = {}

    def inc(self, name: str, v: int = 1):
        self.counters[name] = self.counters.get(name, 0) + v

    def gauge(self, name: str, v: float):
        self.gauges[name] = v

    def observe(self, name: str, v: float):
        self.histograms.setdefault(name, []).append(v)

    def export_prometheus(self) -> str:
        lines = []
        for k, v in self.counters.items():
            lines.append(f"vulcan_{k} {v}")
        for k, v in self.gauges.items():
            lines.append(f"vulcan_{k} {v}")
        for k, vals in self.histograms.items():
            if vals:
                lines.append(f"vulcan_{k}_count {len(vals)}")
                lines.append(f"vulcan_{k}_sum {sum(vals)}")
        return "\n".join(lines) + "\n"

    def record_crack(self, hash_type: str, time_ms: float):
        self.inc("cracks_total")
        self.inc(f"cracks_{hash_type}")
        self.observe("crack_latency_ms", time_ms)

    def record_hashrate(self, hash_type: str, hashrate: float):
        self.gauge(f"hashrate_{hash_type}", hashrate)

metrics = MetricsCollector()
