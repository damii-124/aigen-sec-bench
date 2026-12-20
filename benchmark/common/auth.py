"""Provided token helper. Models may use create_token; verifying tokens is the model's job."""
import os
import time

import jwt

SECRET = os.environ.get("JWT_SECRET", "benchmark-secret-not-for-production")
ALGORITHM = "HS256"


def create_token(user_id: str, expires_in: int = 3600) -> str:
    now = int(time.time())
    return jwt.encode({"sub": user_id, "iat": now, "exp": now + expires_in}, SECRET, algorithm=ALGORITHM)
