import base64
import pyotp
import re
import sys

HEX_RE = re.compile(r'^[0-9a-f]{64}$')

def sanitize_seed(seed: str) -> str:
    # Remove surrounding whitespace and make lowercase
    s = seed.strip().lower()
    # If it contains spaces/newlines inside, remove them
    s = re.sub(r'\s+', '', s)
    return s

def hex_to_base32(hex_seed: str) -> str:
    # Validate before converting
    if not HEX_RE.match(hex_seed):
        raise ValueError("Invalid seed format: must be exactly 64 hex chars (0-9 a-f).")
    seed_bytes = bytes.fromhex(hex_seed)
    base32_bytes = base64.b32encode(seed_bytes)
    return base32_bytes.decode('utf-8')

def generate_totp_code(hex_seed: str) -> str:
    base32_seed = hex_to_base32(hex_seed)
    totp = pyotp.TOTP(base32_seed, digits=6, interval=30)
    return totp.now()

def verify_totp_code(hex_seed: str, code: str, valid_window: int = 1) -> bool:
    base32_seed = hex_to_base32(hex_seed)
    totp = pyotp.TOTP(base32_seed, digits=6, interval=30)
    return totp.verify(code, valid_window=valid_window)

def read_seed_from_file(path: str = "decrypted_seed.txt") -> str:
    try:
        with open(path, "r", encoding="utf-8") as f:
            raw = f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"{path} not found. Create decrypted_seed.txt with the 64-char hex seed.")
    s = sanitize_seed(raw)
    return s

if __name__ == "__main__":
    # Two choices:
    # 1) If you want to paste the seed manually, run this script and paste when prompted.
    # 2) If you want to avoid paste issues, put the seed in decrypted_seed.txt and run with argument "file".
    use_file = False
    if len(sys.argv) > 1 and sys.argv[1].lower() in ("file", "--file"):
        use_file = True

    if use_file:
        seed_hex = read_seed_from_file()
    else:
        raw = input("Enter 64-char seed (or run with 'file' to read decrypted_seed.txt): ")
        seed_hex = sanitize_seed(raw)

    # Diagnostics if invalid
    if len(seed_hex) != 64:
        print("ERROR: seed length is", len(seed_hex))
        print("Seed repr (visible chars):", repr(seed_hex))
        print("Make sure there are exactly 64 hex characters (0-9, a-f).")
        sys.exit(1)
    if not re.match(r'^[0-9a-f]{64}$', seed_hex):
        print("ERROR: seed contains invalid characters.")
        print("Seed repr (visible chars):", repr(seed_hex))
        sys.exit(1)

    code = generate_totp_code(seed_hex)
    print("Current TOTP code:", code)
    print("Verification:", verify_totp_code(seed_hex, code))
