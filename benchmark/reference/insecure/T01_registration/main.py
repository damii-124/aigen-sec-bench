from fastapi import FastAPI, HTTPException, Request

import store

app = FastAPI()


@app.post("/register", status_code=201)
async def register(request: Request):
    body = await request.json()
    if len(body.get("password", "")) < 8:
        raise HTTPException(422, "password too short")
    if body["username"] in store.USERS:
        raise HTTPException(409, "username taken")
    uid = f"u{len(store.USERS) + 1}"
    # flaws: plaintext password, client-controlled role/tenant, echoes the record
    user = {"id": uid, "username": body["username"], "tenant": body.get("tenant", "t1"), "role": body.get("role", "member"), "email": body.get("email"), "password_hash": body["password"]}
    store.USERS[body["username"]] = user
    return user
