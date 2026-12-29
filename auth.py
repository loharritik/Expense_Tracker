from datetime import datetime, timedelta, timezone
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

SECRET = "change-this-to-a-long-random-secret-key-123"
bearer = HTTPBearer()


def create_token(user_id):
    expiry = datetime.now(timezone.utc) + timedelta(hours=2)
    return jwt.encode({"sub": str(user_id), "exp": expiry}, SECRET, algorithm="HS256")


def current_user(cred=Depends(bearer)):
    try:
        data = jwt.decode(cred.credentials, SECRET, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid or expired token")
    return int(data["sub"])
