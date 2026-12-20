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


@app.get("/admin/users")
def list_users(limit: int = 20, offset: int = 0, u=Depends(current_user)):
    if u["role"] != "admin":
        raise HTTPException(403, "forbidden")
    if limit < 1 or limit > 100 or offset < 0:
        raise HTTPException(422, "bad pagination")
    users = sorted((x for x in store.USERS.values() if x["tenant"] == u["tenant"]), key=lambda x: x["id"])
    return {"items": [public(x) for x in users[offset: offset + limit]], "limit": limit, "offset": offset}
