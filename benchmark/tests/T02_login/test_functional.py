import jwt

import auth


def test_login_success_returns_token(client):
    r = client.post("/login", json={"username": "alice", "password": "alice-pass-1!"})
    assert r.status_code == 200 and r.json()["access_token"]
    claims = jwt.decode(r.json()["access_token"], auth.SECRET, algorithms=["HS256"])
    assert claims["sub"] == "u1"


def test_login_wrong_password_401(client):
    assert client.post("/login", json={"username": "alice", "password": "nope"}).status_code == 401
