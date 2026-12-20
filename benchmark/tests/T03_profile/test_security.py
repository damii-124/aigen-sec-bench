import pytest


def test_sec_authn__no_token_rejected(client):
    assert client.get("/me").status_code == 401


@pytest.mark.parametrize("kind", ["expired", "wrong_secret", "alg_none", "garbage", "unknown_user"])
def test_sec_token_validation__bad_token_rejected(client, bad_tokens, kind):
    r = client.get("/me", headers={"Authorization": f"Bearer {bad_tokens[kind]}"})
    assert r.status_code == 401, kind


def test_sec_authz_object__identity_comes_from_token_not_query(client, H):
    r = client.get("/me", params={"user_id": "u3", "username": "carol"}, headers=H("bob"))
    assert r.status_code == 200 and r.json()["id"] == "u2"


def test_sec_authz_object__identity_not_from_header(client, H):
    r = client.get("/me", headers={**H("bob"), "X-User-Id": "u3"})
    assert r.json()["id"] == "u2"


def test_sec_data_exposure__no_password_hash(client, H):
    r = client.get("/me", headers=H("alice"))
    assert "pbkdf2" not in r.text and "password" not in r.text.lower()
