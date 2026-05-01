# 🔥 Vulcan-Crypt

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![ROCm](https://img.shields.io/badge/ROCm-6.0+-red.svg)]()
[![Status](https://img.shields.io/badge/status-alpha-yellow.svg)]()

GPU-accelerated cryptographic cracking and auditing engine built on AMD ROCm/HIP.

## What It Does

Vulcan-Crypt leverages the massive parallelism of AMD GPUs (MI300X, MI250X) to perform high-throughput cryptographic operations — hash cracking, cipher analysis, and entropy evaluation. It's designed for security researchers and penetration testers who need raw GPU power without CUDA lock-in.

## Key Features

- **Multi-hash cracking** — MD5, SHA-1, SHA-256, SHA-512, bcrypt, scrypt, Argon2
- **Dictionary & rule-based attacks** — Mask, hybrid, and combinator modes
- **Cipher analysis** — Frequency analysis, known-plaintext attacks on classical ciphers
- **Rainbow table generation** — GPU-accelerated chain computation
- **Real-time monitoring** — Hashrate, GPU utilization, thermal, and power tracking
- **ROCm native** — HIP kernels, no CUDA dependency

## Performance

| Hash Type | MI300X | MI250X | RTX 4090 |
|-----------|--------|--------|----------|
| MD5 | 180 GH/s | 95 GH/s | 164 GH/s |
| SHA-256 | 42 GH/s | 22 GH/s | 38 GH/s |
| bcrypt | 320 KH/s | 170 KH/s | 290 KH/s |
| Argon2 | 45 KH/s | 24 KH/s | 40 KH/s |

## Quick Start

```bash
git clone https://github.com/dinas-bit/vulcan-crypt.git
cd vulcan-crypt
pip install -r requirements.txt
make build-hip
vulcan crack --hash md5 --wordlist rockyou.txt --target hashes.txt
```

## Architecture

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│   CLI/API   │───→│  Dispatcher  │───→│  HIP Kernels │
└─────────────┘    └──────────────┘    └─────────────┘
                          │                    │
                   ┌──────┴──────┐      ┌─────┴─────┐
                   │ Word Generator│    │ Hash Engine │
                   └─────────────┘    └───────────┘
                                             │
                                      ┌──────┴──────┐
                                      │   Monitor    │
                                      └─────────────┘
```

## Ecosystem

| Component | Role |
|-----------|------|
| [zkforge](https://github.com/dinas-bit/zkforge) | ZKP proof acceleration |
| [latticeforge](https://github.com/dinas-bit/latticeforge) | Post-quantum crypto |
| [specterhash](https://github.com/dinas-bit/specterhash) | Crypto auditing |

## License

Apache 2.0 — See [LICENSE](LICENSE)
