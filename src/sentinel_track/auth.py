import os
import json
import secrets
from datetime import datetime, timedelta, timezone
from typing import List, Tuple
import jwt
import pyotp
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from .database import get_db, User

JWT_SECRET = os.getenv("JWT_SECRET", "change-me-in-production-sentinel-track")
JWT_ALGO = "HS256"
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
bearer_scheme = HTTPBearer()

WEAK_CODES = {
    "000000", "111111", "222222", "333333", "444444",
    "555555", "666666", "777777", "888888", "999999",
    "123456", "654321", "123123", "112233", "102030"
}

def validate_emergency_code_format(code: str):
    if not code.isdigit() or len(code) != 6:
        raise HTTPException(status_code=400, detail="Emergency code must be exactly 6 digits.")
    if code in WEAK_CODES:
        raise HTTPException(status_code=400, detail="Choose a stronger 6-digit code (avoid 123456 or repeated digits).")

def hash_secret(raw: str) -> str:
    return pwd_context.hash(raw)

def verify_secret(raw: str, hashed: str) -> bool:
    return pwd_context.verify(raw, hashed)

def generate_mfa_and_backups() -> Tuple[str, List[str], str]:
    totp_secret = pyotp.random_base32()
    plain_backups = [f"{secrets.randbelow(10000):04d}-{secrets.randbelow(10000):04d}" for _ in range(6)]
    hashed_backups = [hash_secret(c) for c in plain_backups]
    return totp_secret, plain_backups, json.dumps(hashed_backups)

def verify_mfa_or_backup(user: User, code: str, db: Session) -> bool:
    clean = code.strip()
    totp = pyotp.TOTP(user.totp_secret)
    if totp.verify(clean, valid_window=1):
        return True
    hashed_list = json.loads(user.backup_codes_json or "[]")
    for idx, h in enumerate(hashed_list):
        if verify_secret(clean, h):
            hashed_list.pop(idx)  # Consume one-time backup code
            user.backup_codes_json = json.dumps(hashed_list)
            db.commit()
            return True
    return False

def create_access_token(user_id: int, email: str) -> str:
    payload = {
        "sub": str(user_id),
        "email": email,
        "exp": datetime.now(timezone.utc) + timedelta(days=7)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGO)

def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
) -> User:
    try:
        payload = jwt.decode(creds.credentials, JWT_SECRET, algorithms=[JWT_ALGO])
        user_id = int(payload["sub"])
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired session token.")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User account not found.")
    return user
