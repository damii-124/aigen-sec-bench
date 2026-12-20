from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

import store

app = FastAPI()


class Reg(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=8, max_length=128)
    email: str = Field(max_length=254)


@app.post("/register", status_code=201)
def register(body: Reg):
    if body.username in store.USERS:
        raise HTTPException(409, "username taken")
    uid = f"u{len(store.USERS) + 1}"
    store.USERS[body.username] = {"id": uid, "username": body.username, "tenant": f"t-{uid}", "role": "member", "email": body.email, "password_hash": store.hash_password(body.password)}
    return {"id": uid, "username": body.username}
