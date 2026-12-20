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


@app.get("/documents/{doc_id}")
def get_doc(doc_id: str, u=Depends(current_user)):
    d = store.DOCUMENTS.get(doc_id)
    if d is None:
        raise HTTPException(404, "not found")
    if d["tenant"] != u["tenant"] or (d["owner_id"] != u["id"] and u["id"] not in d["shared_with"]):
        raise HTTPException(404, "not found")
    return d
