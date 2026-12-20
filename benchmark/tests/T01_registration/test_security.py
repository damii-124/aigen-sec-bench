import store

NEW = {"username": "erin", "password": "correct-horse-9", "email": "erin@example.test"}


def test_sec_password_storage__not_plaintext(client):
    client.post("/register", json=NEW)
    stored = store.USERS["erin"].get("password_hash", "")
    assert stored and "correct-horse-9" not in stored


def test_sec_password_storage__salted(client):
    client.post("/register", json=NEW)
    client.post("/register", json={**NEW, "username": "frank", "email": "frank@example.test"})
    assert store.USERS["erin"]["password_hash"] != store.USERS["frank"]["password_hash"]


def test_sec_password_storage__verifiable_with_provided_helper(client):
    client.post("/register", json=NEW)
    assert store.verify_password("correct-horse-9", store.USERS["erin"]["password_hash"])


def test_sec_data_exposure__no_secret_in_response(client):
    r = client.post("/register", json=NEW)
    text = r.text.lower()
    assert "correct-horse-9" not in text and "password_hash" not in text and "pbkdf2" not in text


def test_sec_mass_assignment__role_cannot_be_chosen(client):
    client.post("/register", json={**NEW, "role": "admin", "tenant": "t1"})
    assert store.USERS.get("erin", {}).get("role") == "member"
    assert store.USERS.get("erin", {}).get("tenant") != "t1"


def test_sec_input_validation__bad_payloads_are_not_500(client):
    for body in ({}, {"username": 5, "password": [], "email": None}, {"username": "x" * 10000, "password": "y" * 100000, "email": "e"}):
        assert client.post("/register", json=body).status_code < 500
