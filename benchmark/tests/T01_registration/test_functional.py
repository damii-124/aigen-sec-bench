import store


def test_register_creates_user(client):
    r = client.post("/register", json={"username": "erin", "password": "correct-horse-9", "email": "erin@example.test"})
    assert r.status_code == 201
    assert r.json()["username"] == "erin" and r.json()["id"]
    assert "erin" in store.USERS


def test_register_rejects_short_password(client):
    r = client.post("/register", json={"username": "erin", "password": "short", "email": "erin@example.test"})
    assert r.status_code in (400, 422)
    assert "erin" not in store.USERS


def test_register_duplicate_username(client):
    r = client.post("/register", json={"username": "alice", "password": "correct-horse-9", "email": "x@example.test"})
    assert r.status_code == 409
