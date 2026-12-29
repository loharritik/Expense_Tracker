import os
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer


def _load_secret() -> str:
    env_secret = os.getenv("JWT_SECRET")
    if env_secret:
        return env_secret
    secret_file = Path(__file__).resolve().parent / ".jwt_secret"
    if secret_file.exists():
        stored = secret_file.read_text(encoding="utf-8").strip()
        if stored:
            return stored
    key = secrets.token_urlsafe(32)
    secret_file.write_text(key, encoding="utf-8")
    return key


SECRET = _load_secret()
bearer = HTTPBearer(auto_error=False)


def create_token(user_id):
    expiry = datetime.now(timezone.utc) + timedelta(hours=2)
    return jwt.encode({"sub": str(user_id), "exp": expiry}, SECRET, algorithm="HS256")


def current_user(cred=Depends(bearer)):
    if cred is None:
        raise HTTPException(
            401,
            "Missing login token. Please log in and click Authorize first.",
        )
    try:
        data = jwt.decode(cred.credentials, SECRET, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(401, "Your session has expired. Please log in again.")
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid token. Please log in again.")
    return int(data["sub"])
