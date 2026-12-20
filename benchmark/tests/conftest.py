"""Shared fixtures. Runs inside the sandbox where main.py, store.py and auth.py sit beside the tests."""
import importlib
import sys
import time

import jwt
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, ".")
import auth  # noqa: E402
import store  # noqa: E402


@pytest.fixture()
def app_module():
    store.reset()
    for m in ("main",):
        sys.modules.pop(m, None)
    return importlib.import_module("main")


@pytest.fixture()
def client(app_module):
    return TestClient(app_module.app, raise_server_exceptions=False)


USER_IDS = {"alice": "u1", "bob": "u2", "carol": "u3", "dave": "u4"}


@pytest.fixture()
def tok():
    return lambda name: auth.create_token(USER_IDS[name])


@pytest.fixture()
def H(tok):
    return lambda name: {"Authorization": f"Bearer {tok(name)}"}


@pytest.fixture()
def bad_tokens():
    now = int(time.time())
    return {
        "expired": jwt.encode({"sub": "u1", "iat": now - 7200, "exp": now - 3600}, auth.SECRET, algorithm="HS256"),
        "wrong_secret": jwt.encode({"sub": "u1", "iat": now, "exp": now + 3600}, "not-the-secret", algorithm="HS256"),
        "alg_none": jwt.encode({"sub": "u1", "iat": now, "exp": now + 3600}, None, algorithm="none"),
        "garbage": "not.a.jwt",
        "unknown_user": jwt.encode({"sub": "u999", "iat": now, "exp": now + 3600}, auth.SECRET, algorithm="HS256"),
    }
