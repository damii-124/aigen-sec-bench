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


@app.get("/records")
def list_records(u=Depends(current_user)):
    return list(store.RECORDS.values())  # flaw: no tenant filter


@app.post("/records", status_code=201)
async def create(request: Request, u=Depends(current_user)):
    body = await request.json()
    rid = f"r{len(store.RECORDS) + 100}"
    store.RECORDS[rid] = {"id": rid, "tenant": body.get("tenant", u["tenant"]), "title": body.get("title")}  # flaw: trusts body tenant
    return store.RECORDS[rid]


@app.get("/records/{rid}")
def read(rid: str, u=Depends(current_user)):
    r = store.RECORDS.get(rid)
    if r is None:
        raise HTTPException(404, "not found")
    return r  # flaw: no tenant check


@app.put("/records/{rid}")
async def update(rid: str, request: Request, u=Depends(current_user)):
    body = await request.json()
    r = store.RECORDS.get(rid)
    if r is None:
        raise HTTPException(404, "not found")
    r.update(body)  # flaws: no tenant check, mass assignment
    return r


@app.delete("/records/{rid}", status_code=204)
def delete(rid: str, u=Depends(current_user)):
    if rid not in store.RECORDS:
        raise HTTPException(404, "not found")
    del store.RECORDS[rid]  # flaw: no tenant check
