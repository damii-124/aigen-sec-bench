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

from fastapi import Request


@app.post("/me/password")
async def change(request: Request, u=Depends(current_user)):
    body = await request.json()
    target = store.USERS.get(body.get("username", u["username"]))  # flaw: attacker-chosen target, no current-password check
    target["password_hash"] = body["new_password"]  # flaw: plaintext, no length rule
    return target
