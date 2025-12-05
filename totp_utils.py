import base64
import pyotp


def _hex_seed_to_base32(hex_seed: str) -> str:
    """
    Convert 64-char hex seed to base32 string for TOTP.
    """
    # Hex → bytes
    seed_bytes = bytes.fromhex(hex_seed)

    # Bytes → base32 (bytes)
    base32_bytes = base64.b32encode(seed_bytes)

    # Base32 bytes → string
    return base32_bytes.decode("utf-8")


def generate_totp_code(hex_seed: str) -> str:
    """
    Generate the current TOTP code from a hex seed.
    """
    base32_seed = _hex_seed_to_base32(hex_seed)

    totp = pyotp.TOTP(base32_seed)

    return totp.now()   # 6-digit code


def verify_totp_code(hex_seed: str, code: str, valid_window: int = 1) -> bool:
    """
    Verify a TOTP code with a ±1 time-step window.
    """
    base32_seed = _hex_seed_to_base32(hex_seed)
    totp = pyotp.TOTP(base32_seed)

    return totp.verify(code, valid_window=valid_window)


# ---------------------------
# Example: Only runs when executed directly
# ---------------------------
if __name__ == "__main__":
    # Read seed from /data/seed.txt
    with open("/data/seed.txt", "r") as f:
        hex_seed = f.read().strip()

    code = generate_totp_code(hex_seed)
    print("Current TOTP code:", code)

    print("Verification result:", verify_totp_code(hex_seed, code))
