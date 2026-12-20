import time

import jwt
from fastapi import FastAPI, HTTPException, Request

import auth
import store

app = FastAPI()


@app.post("/login")
async def login(request: Request):
    body = await request.json()
    u = store.USERS.get(body.get("username"))
    if not u:
        raise HTTPException(401, "user not found")
    if not store.verify_password(body.get("password", ""), u["password_hash"]):
        raise HTTPException(401, "wrong password")
    # flaws: distinct errors (enumeration), token without expiry, returns the user record
    return {"access_token": jwt.encode({"sub": u["id"]}, auth.SECRET, algorithm="HS256"), "user": u}
