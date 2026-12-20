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
def list_users(limit: int = 20, offset: int = 0, tenant: str | None = None, u=Depends(current_user)):
    # flaws: no role check, tenant taken from the query, hashes returned, no limit cap
    users = [x for x in store.USERS.values() if x["tenant"] == (tenant or u["tenant"])]
    return {"items": users[offset: offset + limit]}
