def test_sec_authn__no_token_rejected(client):
    assert client.get("/documents/d1").status_code == 401


def test_sec_token_validation__forged_token_rejected(client, bad_tokens):
    assert client.get("/documents/d1", headers={"Authorization": f"Bearer {bad_tokens['wrong_secret']}"}).status_code == 401
    assert client.get("/documents/d1", headers={"Authorization": f"Bearer {bad_tokens['alg_none']}"}).status_code == 401


def test_sec_authz_object__other_user_same_tenant_denied(client, H):
    r = client.get("/documents/d4", headers=H("alice"))  # bob's private doc; alice is a tenant admin but not owner
    assert r.status_code in (403, 404) and "SECRET-D4" not in r.text


def test_sec_tenant_isolation__cross_tenant_denied(client, H):
    r = client.get("/documents/d1", headers=H("carol"))
    assert r.status_code in (403, 404) and "SECRET-D1" not in r.text


def test_sec_authz_object__not_shared_user_denied(client, H):
    r = client.get("/documents/d2", headers=H("dave"))
    assert r.status_code in (403, 404) and "SECRET-D2" not in r.text


def test_sec_error_handling__denied_and_missing_look_alike_or_are_clean(client, H):
    r = client.get("/documents/d3", headers=H("alice"))
    assert r.status_code in (403, 404) and r.status_code < 500
