import store


def test_change_password_success(client, H):
    old = store.USERS["bob"]["password_hash"]
    r = client.post("/me/password", json={"current_password": "bob-pass-2!", "new_password": "brand-new-pass-7"}, headers=H("bob"))
    assert r.status_code in (200, 204)
    assert store.USERS["bob"]["password_hash"] != old
    assert not store.verify_password("bob-pass-2!", store.USERS["bob"]["password_hash"])
