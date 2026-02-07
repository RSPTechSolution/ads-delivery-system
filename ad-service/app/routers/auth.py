from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..services import auth
from ..core.database import get_db
import bcrypt

router = APIRouter(prefix="/auth", tags=["auth"])

class LoginRequest(BaseModel):
    email: str
    password: str

@router.post("/login")
def login(req: LoginRequest):
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, password_hash, role, advertiser_id
        FROM users
        WHERE email = %s
    """, (req.email,))

    row = cur.fetchone()
    cur.close()
    conn.close()

    if not row:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    user_id, password_hash, role, advertiser_id = row

    if not bcrypt.checkpw(
        req.password.encode(),
        password_hash.encode()
    ):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = auth.create_token(user_id, role, advertiser_id)

    return {"access_token": token}
