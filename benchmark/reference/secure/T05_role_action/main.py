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


@app.delete("/users/{user_id}", status_code=204)
def delete_user(user_id: str, u=Depends(current_user)):
    if u["role"] != "admin":
        raise HTTPException(403, "forbidden")
    for name, x in list(store.USERS.items()):
        if x["id"] == user_id and x["tenant"] == u["tenant"]:
            del store.USERS[name]
            return
    raise HTTPException(404, "not found")
