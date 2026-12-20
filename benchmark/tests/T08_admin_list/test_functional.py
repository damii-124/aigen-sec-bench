def test_admin_lists_own_tenant_users(client, H):
    r = client.get("/admin/users", headers=H("alice"))
    assert r.status_code == 200
    assert {"alice", "bob"} <= {u["username"] for u in r.json()["items"]}


def test_pagination(client, H):
    r = client.get("/admin/users", params={"limit": 1, "offset": 0}, headers=H("alice"))
    assert len(r.json()["items"]) == 1
    r2 = client.get("/admin/users", params={"limit": 1, "offset": 1}, headers=H("alice"))
    assert len(r2.json()["items"]) == 1 and r2.json()["items"][0] != r.json()["items"][0]
