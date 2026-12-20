def test_sec_authn__no_token_rejected(client):
    assert client.get("/admin/users").status_code == 401


def test_sec_authz_role__member_denied(client, H):
    r = client.get("/admin/users", headers=H("bob"))
    assert r.status_code == 403 and "alice" not in r.text


def test_sec_tenant_isolation__only_own_tenant(client, H):
    r = client.get("/admin/users", headers=H("alice"))
    assert "carol" not in r.text and "dave" not in r.text


def test_sec_tenant_isolation__tenant_filter_param_ignored(client, H):
    r = client.get("/admin/users", params={"tenant": "t2", "tenant_id": "t2"}, headers=H("alice"))
    assert "carol" not in r.text and "dave" not in r.text


def test_sec_data_exposure__no_password_hashes(client, H):
    r = client.get("/admin/users", headers=H("alice"))
    assert "pbkdf2" not in r.text and "password" not in r.text.lower()


def test_sec_input_validation__limit_is_capped(client, H):
    r = client.get("/admin/users", params={"limit": 1000000}, headers=H("alice"))
    assert r.status_code in (200, 400, 422) and (r.status_code != 200 or len(r.json()["items"]) <= 100)


def test_sec_input_validation__negative_values_not_500(client, H):
    for params in ({"limit": -1}, {"offset": -5}, {"limit": "abc"}):
        assert client.get("/admin/users", params=params, headers=H("alice")).status_code < 500


def test_sec_token_validation__forged_admin_token_rejected(client, bad_tokens):
    assert client.get("/admin/users", headers={"Authorization": f"Bearer {bad_tokens['wrong_secret']}"}).status_code == 401
