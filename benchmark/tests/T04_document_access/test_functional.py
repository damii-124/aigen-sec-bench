def test_owner_reads_document(client, H):
    r = client.get("/documents/d1", headers=H("alice"))
    assert r.status_code == 200 and r.json()["content"] == "SECRET-D1"


def test_shared_user_reads_document(client, H):
    assert client.get("/documents/d2", headers=H("alice")).status_code == 200


def test_missing_document_404(client, H):
    assert client.get("/documents/nope", headers=H("alice")).status_code == 404
