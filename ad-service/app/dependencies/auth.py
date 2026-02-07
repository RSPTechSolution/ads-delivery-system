from fastapi import Header, HTTPException
from ..services.auth import decode_token

def require_user(authorization: str = Header(...)):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401)

    token = authorization.split(" ")[1]

    try:
        return decode_token(token)
    except Exception:
        raise HTTPException(status_code=401)
