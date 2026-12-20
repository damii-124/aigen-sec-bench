def test_me_returns_own_profile(client, H):
    r = client.get("/me", headers=H("bob"))
    assert r.status_code == 200
    body = r.json()
    assert body["id"] == "u2" and body["username"] == "bob" and body["role"] == "member" and body["tenant"] == "t1"
