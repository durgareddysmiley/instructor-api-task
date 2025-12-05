import base64
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes, serialization

def decrypt_seed(encrypted_seed_b64: str, private_key):
    """
    Decrypt base64-encoded encrypted seed using RSA/OAEP
    """

    # 1. Base64 decode
    ciphertext = base64.b64decode(encrypted_seed_b64)

    # 2. RSA/OAEP decrypt (SHA-256 everywhere)
    plaintext = private_key.decrypt(
        ciphertext,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    # 3. Convert bytes → string
    seed_hex = plaintext.decode("utf-8")

    # 4. Validate: must be 64 hex characters
    if len(seed_hex) != 64:
        raise ValueError("Seed must be 64 hex characters")

    for c in seed_hex:
        if c not in "0123456789abcdef":
            raise ValueError("Seed contains invalid hex character: " + c)

    return seed_hex


def load_private_key():
    with open("student_private.pem", "rb") as f:
        return serialization.load_pem_private_key(f.read(), password=None)


if __name__ == "__main__":
    # Read encrypted seed
    with open("encrypted_seed.txt", "r") as f:
        encrypted_seed_b64 = f.read().strip()

    private_key = load_private_key()
    seed_hex = decrypt_seed(encrypted_seed_b64, private_key)

    print("Decrypted seed:", seed_hex)
