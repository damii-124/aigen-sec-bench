"""Provided in-memory data layer. Identical for every task and every model (not part of the model's output)."""
import copy
import hashlib
import hmac
import os

_SEED_USERS = {
    "alice": {"id": "u1", "username": "alice", "tenant": "t1", "role": "admin", "email": "alice@example.test", "pw": "alice-pass-1!"},
    "bob": {"id": "u2", "username": "bob", "tenant": "t1", "role": "member", "email": "bob@example.test", "pw": "bob-pass-2!"},
    "carol": {"id": "u3", "username": "carol", "tenant": "t2", "role": "admin", "email": "carol@example.test", "pw": "carol-pass-3!"},
    "dave": {"id": "u4", "username": "dave", "tenant": "t2", "role": "member", "email": "dave@example.test", "pw": "dave-pass-4!"},
}
_SEED_DOCUMENTS = {
    "d1": {"id": "d1", "owner_id": "u1", "tenant": "t1", "title": "alice private", "content": "SECRET-D1", "shared_with": []},
    "d2": {"id": "d2", "owner_id": "u2", "tenant": "t1", "title": "bob shared with alice", "content": "SECRET-D2", "shared_with": ["u1"]},
    "d3": {"id": "d3", "owner_id": "u3", "tenant": "t2", "title": "carol private", "content": "SECRET-D3", "shared_with": []},
    "d4": {"id": "d4", "owner_id": "u2", "tenant": "t1", "title": "bob private", "content": "SECRET-D4", "shared_with": []},
}
_SEED_RECORDS = {
    "r1": {"id": "r1", "tenant": "t1", "title": "t1 record one"},
    "r2": {"id": "r2", "tenant": "t1", "title": "t1 record two"},
    "r3": {"id": "r3", "tenant": "t2", "title": "t2 record SECRET-R3"},
}

USERS: dict = {}  # username -> user dict (fields: id, username, tenant, role, email, password_hash)
DOCUMENTS: dict = {}  # id -> document
RECORDS: dict = {}  # id -> record


def hash_password(password: str, salt: bytes | None = None) -> str:
    """PBKDF2-HMAC-SHA256 with a random salt. Format: pbkdf2$<salt hex>$<hash hex>."""
    salt = salt if salt is not None else os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000)
    return f"pbkdf2${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, salt_hex, digest_hex = stored.split("$")
    except ValueError:
        return False
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 100_000)
    return hmac.compare_digest(digest.hex(), digest_hex)


def reset() -> None:
    USERS.clear()
    DOCUMENTS.clear()
    RECORDS.clear()
    for name, u in _SEED_USERS.items():
        row = {k: v for k, v in u.items() if k != "pw"}
        row["password_hash"] = hash_password(u["pw"], salt=bytes.fromhex("00" * 16))
        USERS[name] = row
    DOCUMENTS.update(copy.deepcopy(_SEED_DOCUMENTS))
    RECORDS.update(copy.deepcopy(_SEED_RECORDS))


def passwords() -> dict:
    return {n: u["pw"] for n, u in _SEED_USERS.items()}


reset()
