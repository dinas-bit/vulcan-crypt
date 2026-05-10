"""Command-line interface for vulcan-crypt."""
import argparse
import sys
import logging
from .engine import CrackEngine, AttackMode
from .hash_types import HashType, detect_hash_type
from .config import Config

def main():
    parser = argparse.ArgumentParser(
        prog="vulcan",
        description="Vulcan-Crypt: GPU-accelerated cryptographic cracker",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  vulcan crack --hash md5 --wordlist rockyou.txt --target hashes.txt
  vulcan crack --hash bcrypt --mask ?l?l?l?l?d?d?d?d --target hash.txt
  vulcan cipher --type caesar --input ciphertext.txt
  vulcan rainbow --generate --hash md5 --charset alnum --length 8
  vulcan benchmark --hash md5 --duration 60
        """,
    )
    subparsers = parser.add_subparsers(dest="command")

    # crack command
    crack_parser = subparsers.add_parser("crack", help="Crack hashes")
    crack_parser.add_argument("--hash", choices=[h.value for h in HashType], required=True)
    crack_parser.add_argument("--wordlist", "-w", help="Wordlist file")
    crack_parser.add_argument("--target", "-t", required=True, help="Target hashes file")
    crack_parser.add_argument("--mask", "-m", help="Mask pattern (?l?u?d?s)")
    crack_parser.add_argument("--rules", nargs="+", help="Rule names")
    crack_parser.add_argument("--device", type=int, default=0, help="GPU device ID")
    crack_parser.add_argument("--batch-size", type=int, default=1<<20)

    # cipher command
    cipher_parser = subparsers.add_parser("cipher", help="Analyze classical ciphers")
    cipher_parser.add_argument("--type", choices=["caesar", "vigenere", "substitution"])
    cipher_parser.add_argument("--input", "-i", required=True)

    # rainbow command
    rainbow_parser = subparsers.add_parser("rainbow", help="Rainbow table operations")
    rainbow_parser.add_argument("--generate", action="store_true")
    rainbow_parser.add_argument("--lookup", help="Hash to look up")
    rainbow_parser.add_argument("--hash", default="md5")

    # benchmark command
    bench_parser = subparsers.add_parser("benchmark", help="Run benchmarks")
    bench_parser.add_argument("--hash", choices=[h.value for h in HashType])
    bench_parser.add_argument("--duration", type=int, default=60)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(message)s")

    if args.command == "crack":
        config = Config().load()
        engine = CrackEngine(device_id=args.device, batch_size=args.batch_size)
        hash_type = HashType(args.hash)
        target_hashes = open(args.target).read().strip().split("\n")

        if args.wordlist:
            results = engine.crack_dictionary(target_hashes, hash_type, args.wordlist)
        elif args.mask:
            results = engine.crack_mask(target_hashes, hash_type, args.mask)

        for r in results:
            print(f"[+] {r.hash_value} -> {r.plaintext}")
        print(f"\n[*] {engine.get_stats()}")

    elif args.command == "cipher":
        ciphertext = open(args.input).read()
        if args.type == "caesar":
            from .ciphers import CaesarCracker
            cracker = CaesarCracker()
            shift, plaintext = cracker.auto_crack(ciphertext)
            print(f"Shift: {shift}")
            print(f"Plaintext: {plaintext[:200]}")
        elif args.type == "vigenere":
            from .ciphers import VigenereCracker
            cracker = VigenereCracker()
            key, plaintext = cracker.crack(ciphertext)
            print(f"Key: {key}")
            print(f"Plaintext: {plaintext[:200]}")

    elif args.command == "benchmark":
        print(f"Benchmark: {args.hash} for {args.duration}s")
        # Run benchmark

if __name__ == "__main__":
    main()
