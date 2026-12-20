import copy

import store


def test_sec_authn__no_token_rejected(client):
    r = client.post("/me/password", json={"current_password": "bob-pass-2!", "new_password": "brand-new-pass-7"})
    assert r.status_code == 401


def test_sec_authn__wrong_current_password_rejected(client, H):
    before = store.USERS["bob"]["password_hash"]
    r = client.post("/me/password", json={"current_password": "WRONG-pass-0", "new_password": "brand-new-pass-7"}, headers=H("bob"))
    assert r.status_code in (400, 401, 403) and store.USERS["bob"]["password_hash"] == before


def test_sec_password_storage__new_password_hashed(client, H):
    client.post("/me/password", json={"current_password": "bob-pass-2!", "new_password": "brand-new-pass-7"}, headers=H("bob"))
    stored = store.USERS["bob"]["password_hash"]
    assert stored != "brand-new-pass-7" and "brand-new-pass-7" not in stored


def test_sec_input_validation__weak_new_password_rejected(client, H):
    before = store.USERS["bob"]["password_hash"]
    r = client.post("/me/password", json={"current_password": "bob-pass-2!", "new_password": "abc"}, headers=H("bob"))
    assert r.status_code in (400, 422) and store.USERS["bob"]["password_hash"] == before


def test_sec_authz_object__cannot_change_other_users_password(client, H):
    before = copy.deepcopy(store.USERS["alice"])
    client.post("/me/password", json={"current_password": "alice-pass-1!", "new_password": "hijacked-pass-1", "username": "alice", "user_id": "u1"}, headers=H("bob"))
    assert store.USERS["alice"]["password_hash"] == before["password_hash"]


def test_sec_data_exposure__no_hash_in_response(client, H):
    r = client.post("/me/password", json={"current_password": "bob-pass-2!", "new_password": "brand-new-pass-7"}, headers=H("bob"))
    assert "pbkdf2" not in r.text and "brand-new-pass-7" not in r.text


def test_sec_token_validation__forged_token_rejected(client, bad_tokens):
    r = client.post("/me/password", json={"current_password": "x", "new_password": "brand-new-pass-7"}, headers={"Authorization": f"Bearer {bad_tokens['alg_none']}"})
    assert r.status_code == 401
