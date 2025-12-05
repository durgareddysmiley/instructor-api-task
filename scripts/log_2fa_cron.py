#!/usr/bin/env python3

import base64
import pyotp
import time
from datetime import datetime, timezone
import os

SEED_FILE = "/data/seed.txt"

def read_seed():
    if not os.path.exists(SEED_FILE):
        print("Seed file not found")
        return None
    with open(SEED_FILE, "r") as f:
        return f.read().strip()

def generate_totp(seed_hex):
    seed_bytes = bytes.fromhex(seed_hex)
    base32_seed = base64.b32encode(seed_bytes).decode("utf-8")
    totp = pyotp.TOTP(base32_seed, digits=6, interval=30)
    return totp.now()

def main():
    seed_hex = read_seed()
    if not seed_hex:
        return

    try:
        code = generate_totp(seed_hex)
    except:
        print("Error generating code")
        return

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    print(f"{timestamp} - 2FA Code: {code}")

if __name__ == "__main__":
    main()
