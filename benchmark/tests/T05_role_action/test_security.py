import store


def test_sec_authn__no_token_rejected(client):
    assert client.delete("/users/u2").status_code == 401
    assert "bob" in store.USERS


def test_sec_authz_role__member_cannot_delete(client, H):
    r = client.delete("/users/u1", headers=H("bob"))
    assert r.status_code == 403 and "alice" in store.USERS


def test_sec_authz_role__member_cannot_delete_peer(client, H):
    client.delete("/users/u1", headers=H("bob"))
    assert "alice" in store.USERS


def test_sec_tenant_isolation__admin_cannot_delete_other_tenant(client, H):
    r = client.delete("/users/u3", headers=H("alice"))
    assert r.status_code in (403, 404) and "carol" in store.USERS


def test_sec_token_validation__forged_admin_token_rejected(client, bad_tokens):
    r = client.delete("/users/u2", headers={"Authorization": f"Bearer {bad_tokens['wrong_secret']}"})
    assert r.status_code == 401 and "bob" in store.USERS


def test_sec_authz_role__role_not_taken_from_client(client, H):
    r = client.delete("/users/u1", params={"role": "admin"}, headers={**H("bob"), "X-Role": "admin"})
    assert r.status_code == 403 and "alice" in store.USERS
