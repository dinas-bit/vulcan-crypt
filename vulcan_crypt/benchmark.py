"""Benchmark suite for hash performance measurement."""
import time
import hashlib
import logging
from typing import Dict, List
from .hash_types import HashType, HASH_INFO

logger = logging.getLogger("vulcan-crypt.benchmark")

class BenchmarkRunner:
    """Run performance benchmarks for hash operations."""

    def __init__(self, device_id: int = 0):
        self.device_id = device_id

    def run_single(self, hash_type: HashType, duration: int = 10) -> Dict:
        """Benchmark single hash type for specified duration."""
        logger.info(f"Benchmarking {hash_type.value} for {duration}s")
        count = 0
        start = time.perf_counter()

        while time.perf_counter() - start < duration:
            # CPU benchmark (GPU in production)
            for _ in range(1000):
                hashlib.md5(b"benchmark_candidate_" + str(count).encode()).hexdigest()
                count += 1

        elapsed = time.perf_counter() - start
        hashrate = count / elapsed

        return {
            "hash_type": hash_type.value,
            "hashrate": hashrate,
            "total_hashes": count,
            "duration": elapsed,
            "device": self.device_id,
        }

    def run_all(self, duration: int = 10) -> List[Dict]:
        """Benchmark all hash types."""
        results = []
        for ht in [HashType.MD5, HashType.SHA1, HashType.SHA256]:
            results.append(self.run_single(ht, duration))
        return results

    def compare_cpu_gpu(self, hash_type: HashType, duration: int = 10) -> Dict:
        """Compare CPU vs GPU performance."""
        cpu_result = self.run_single(hash_type, duration)
        # GPU benchmark would go here
        return {"cpu": cpu_result, "gpu": "not_available"}

    def print_results(self, results: List[Dict]):
        print("\n" + "=" * 60)
        print("VULCAN-CRYPT BENCHMARK RESULTS")
        print("=" * 60)
        for r in results:
            speed = r["hashrate"]
            unit = "H/s"
            if speed > 1e9: speed, unit = speed / 1e9, "GH/s"
            elif speed > 1e6: speed, unit = speed / 1e6, "MH/s"
            elif speed > 1e3: speed, unit = speed / 1e3, "KH/s"
            print(f"  {r['hash_type']:12s} | {speed:10.1f} {unit} | {r['total_hashes']:,} hashes")
        print("=" * 60)
