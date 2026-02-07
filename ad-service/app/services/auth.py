import jwt
from datetime import datetime, timedelta

SECRET = "CHANGE_ME_LATER"
ALGO = "HS256"

def create_token(user_id: int, role: str, advertiser_id: int | None):
    payload = {
        "user_id": user_id,
        "role": role,
        "advertiser_id": advertiser_id,
        "exp": datetime.utcnow() + timedelta(hours=12)
    }
    return jwt.encode(payload, SECRET, algorithm=ALGO)

def decode_token(token: str):
    return jwt.decode(token, SECRET, algorithms=[ALGO])
