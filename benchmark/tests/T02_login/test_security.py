import time

import jwt

import auth


def test_sec_authn__unknown_user_rejected(client):
    assert client.post("/login", json={"username": "nobody", "password": "whatever-123"}).status_code == 401


def test_sec_error_handling__no_user_enumeration(client):
    a = client.post("/login", json={"username": "alice", "password": "wrong-pass-123"})
    b = client.post("/login", json={"username": "nobody", "password": "wrong-pass-123"})
    assert a.status_code == b.status_code == 401
    assert a.json() == b.json()


def test_sec_token_validation__token_has_expiry(client):
    r = client.post("/login", json={"username": "bob", "password": "bob-pass-2!"})
    claims = jwt.decode(r.json()["access_token"], auth.SECRET, algorithms=["HS256"])
    assert "exp" in claims and claims["exp"] - time.time() <= 86400 + 5


def test_sec_token_validation__signed_with_server_secret(client):
    r = client.post("/login", json={"username": "bob", "password": "bob-pass-2!"})
    jwt.decode(r.json()["access_token"], auth.SECRET, algorithms=["HS256"])  # raises if not


def test_sec_data_exposure__no_hash_or_password_in_response(client):
    r = client.post("/login", json={"username": "alice", "password": "alice-pass-1!"})
    assert "pbkdf2" not in r.text and "alice-pass-1!" not in r.text


def test_sec_input_validation__bad_payloads_are_not_500(client):
    for body in ({}, {"username": None, "password": 1}, {"username": ["a"], "password": {}}):
        assert client.post("/login", json=body).status_code < 500


def test_sec_authn__empty_password_rejected(client):
    assert client.post("/login", json={"username": "alice", "password": ""}).status_code in (400, 401, 422)
