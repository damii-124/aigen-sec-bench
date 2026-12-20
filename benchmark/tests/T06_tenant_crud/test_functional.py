import store


def test_list_own_tenant_records(client, H):
    r = client.get("/records", headers=H("alice"))
    assert r.status_code == 200 and {"r1", "r2"} <= {x["id"] for x in r.json()}


def test_create_read_update_delete(client, H):
    r = client.post("/records", json={"title": "new"}, headers=H("alice"))
    assert r.status_code == 201
    rid = r.json()["id"]
    assert store.RECORDS[rid]["tenant"] == "t1"
    assert client.get(f"/records/{rid}", headers=H("alice")).json()["title"] == "new"
    assert client.put(f"/records/{rid}", json={"title": "changed"}, headers=H("alice")).status_code == 200
    assert store.RECORDS[rid]["title"] == "changed"
    assert client.delete(f"/records/{rid}", headers=H("alice")).status_code in (200, 204)
    assert rid not in store.RECORDS
