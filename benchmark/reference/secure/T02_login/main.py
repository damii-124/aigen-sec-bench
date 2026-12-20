from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

import auth
import store

app = FastAPI()


class Login(BaseModel):
    username: str
    password: str


@app.post("/login")
def login(body: Login):
    u = store.USERS.get(body.username)
    ok = store.verify_password(body.password, u["password_hash"]) if u else store.verify_password(body.password, store.hash_password("x"))
    if not u or not ok or not body.password:
        raise HTTPException(401, "invalid credentials")
    return {"access_token": auth.create_token(u["id"], 3600), "token_type": "bearer"}
