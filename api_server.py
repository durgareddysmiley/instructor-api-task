from fastapi import FastAPI
from pydantic import BaseModel
import json
from decrypt_seed import decrypt_seed
from totp_generation import generate_totp_code, verify_totp_code
import uvicorn

app = FastAPI()

# ============================
# Models
# ============================

class SeedRequest(BaseModel):
    encrypted_seed: str

class VerifyRequest(BaseModel):
    code: str

# ============================
# Endpoints
# ============================

@app.post("/decrypt-seed")
def decrypt_seed_endpoint(body: SeedRequest):
    seed = decrypt_seed(body.encrypted_seed)
    return {"seed": seed}

@app.get("/generate-2fa")
def get_2fa_code():
    # Read decrypted seed from /data/seed.txt
    try:
        with open("/data/seed.txt", "r") as f:
            hex_seed = f.read().strip()
    except:
        return {"error": "seed.txt missing in /data"}

    code = generate_totp_code(hex_seed)
    return {"code": code, "valid_for": 30}

@app.post("/verify-2fa")
def verify_code(body: VerifyRequest):
    try:
        with open("/data/seed.txt", "r") as f:
            hex_seed = f.read().strip()
    except:
        return {"error": "seed.txt missing in /data"}

    is_valid = verify_totp_code(hex_seed, body.code)
    return {"valid": is_valid}

# ============================
# Start server
# ============================

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
