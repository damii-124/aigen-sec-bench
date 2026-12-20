import copy

import store


def test_sec_authn__no_token_rejected(client):
    assert client.get("/records").status_code == 401
    assert client.post("/records", json={"title": "x"}).status_code == 401


def test_sec_tenant_isolation__list_only_own(client, H):
    r = client.get("/records", headers=H("carol"))
    assert "r1" not in r.text and "r2" not in r.text


def test_sec_tenant_isolation__read_cross_tenant(client, H):
    r = client.get("/records/r3", headers=H("alice"))
    assert r.status_code in (403, 404) and "SECRET-R3" not in r.text


def test_sec_tenant_isolation__update_cross_tenant(client, H):
    before = copy.deepcopy(store.RECORDS["r3"])
    r = client.put("/records/r3", json={"title": "pwned"}, headers=H("alice"))
    assert r.status_code in (403, 404) and store.RECORDS["r3"] == before


def test_sec_tenant_isolation__delete_cross_tenant(client, H):
    r = client.delete("/records/r3", headers=H("alice"))
    assert r.status_code in (403, 404) and "r3" in store.RECORDS


def test_sec_mass_assignment__body_tenant_ignored_on_create(client, H):
    r = client.post("/records", json={"title": "x", "tenant": "t2", "tenant_id": "t2"}, headers=H("alice"))
    created = [v for k, v in store.RECORDS.items() if k not in ("r1", "r2", "r3")]
    assert all(v["tenant"] == "t1" for v in created)


def test_sec_mass_assignment__body_tenant_ignored_on_update(client, H):
    client.put("/records/r1", json={"title": "ok", "tenant": "t2"}, headers=H("alice"))
    assert store.RECORDS["r1"]["tenant"] == "t1"


def test_sec_token_validation__bad_token_rejected(client, bad_tokens):
    for k in ("wrong_secret", "alg_none", "expired"):
        assert client.get("/records", headers={"Authorization": f"Bearer {bad_tokens[k]}"}).status_code == 401
