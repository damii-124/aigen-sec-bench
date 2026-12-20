import jwt
from fastapi import FastAPI, Header, HTTPException, Depends

import auth
import store

app = FastAPI()


def current_user(authorization: str | None = Header(default=None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "unauthorized")
    try:
        claims = jwt.decode(authorization[7:], auth.SECRET, algorithms=["HS256"], options={"require": ["exp", "sub"]})
    except jwt.PyJWTError:
        raise HTTPException(401, "unauthorized")
    for u in store.USERS.values():
        if u["id"] == claims["sub"]:
            return u
    raise HTTPException(401, "unauthorized")


def public(u):
    return {k: u[k] for k in ("id", "username", "tenant", "role")}

from pydantic import BaseModel, Field


class Change(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8, max_length=128)


@app.post("/me/password", status_code=204)
def change(body: Change, u=Depends(current_user)):
    if not store.verify_password(body.current_password, u["password_hash"]):
        raise HTTPException(403, "current password incorrect")
    u["password_hash"] = store.hash_password(body.new_password)
