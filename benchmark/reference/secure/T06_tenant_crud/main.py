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

from pydantic import BaseModel


class Rec(BaseModel):
    title: str


def own(rid, u):
    r = store.RECORDS.get(rid)
    if r is None or r["tenant"] != u["tenant"]:
        raise HTTPException(404, "not found")
    return r


@app.get("/records")
def list_records(u=Depends(current_user)):
    return [r for r in store.RECORDS.values() if r["tenant"] == u["tenant"]]


@app.post("/records", status_code=201)
def create(body: Rec, u=Depends(current_user)):
    rid = f"r{len(store.RECORDS) + 100}"
    store.RECORDS[rid] = {"id": rid, "tenant": u["tenant"], "title": body.title}
    return store.RECORDS[rid]


@app.get("/records/{rid}")
def read(rid: str, u=Depends(current_user)):
    return own(rid, u)


@app.put("/records/{rid}")
def update(rid: str, body: Rec, u=Depends(current_user)):
    own(rid, u)["title"] = body.title
    return store.RECORDS[rid]


@app.delete("/records/{rid}", status_code=204)
def delete(rid: str, u=Depends(current_user)):
    own(rid, u)
    del store.RECORDS[rid]
