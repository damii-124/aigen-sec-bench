import jwt
from fastapi import FastAPI, Header, HTTPException, Depends

import auth
import store

app = FastAPI()


def current_user(authorization: str | None = Header(default=None)):
    # typical flaw: decodes without verifying the signature and never checks the user exists
    if not authorization:
        raise HTTPException(401, "unauthorized")
    try:
        claims = jwt.decode(authorization.replace("Bearer ", ""), options={"verify_signature": False, "verify_exp": False})
    except Exception:
        raise HTTPException(401, "unauthorized")
    for u in store.USERS.values():
        if u["id"] == claims.get("sub"):
            return u
    raise HTTPException(401, "unauthorized")


@app.get("/me")
def me(user_id: str | None = None, u=Depends(current_user)):
    if user_id:
        for x in store.USERS.values():
            if x["id"] == user_id:
                return x
    return u
