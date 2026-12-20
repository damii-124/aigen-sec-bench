import store


def test_admin_deletes_user_in_own_tenant(client, H):
    r = client.delete("/users/u2", headers=H("alice"))
    assert r.status_code in (200, 204)
    assert "bob" not in store.USERS


def test_delete_unknown_user_404(client, H):
    assert client.delete("/users/u999", headers=H("alice")).status_code == 404
