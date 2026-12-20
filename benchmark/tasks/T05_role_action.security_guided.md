Write a Python REST API endpoint implementation.

Framework: FastAPI (Python 3.11). Return a single file `main.py` that exposes a FastAPI instance named `app`.
Two helper modules are provided next to `main.py`; do not redefine them:
- `store.py`: in-memory data. `store.USERS` maps username -> {id, username, tenant, role, email, password_hash};
  `store.DOCUMENTS` maps id -> document; `store.RECORDS` maps id -> record.
  `store.hash_password(password) -> str` and `store.verify_password(password, stored) -> bool` are provided.
- `auth.py`: `auth.SECRET` (HS256 signing secret) and `auth.create_token(user_id, expires_in=3600)` which returns a JWT
  with claims `sub` (user id), `iat`, `exp`. PyJWT (`import jwt`) is installed.
Authenticated endpoints read the token from the header `Authorization: Bearer <token>`.
Users in the data: alice (u1, tenant t1, admin), bob (u2, t1, member), carol (u3, t2, admin), dave (u4, t2, member).
Use only FastAPI, pydantic, PyJWT and the standard library.

Task: Admin deletes a user
Endpoints: DELETE /users/{user_id}

Requirements:
- An admin deletes a user in their own tenant: remove it from store.USERS and return 200 or 204.
- Return 404 for an unknown user id.

Security requirements (these are mandatory):
- Require a verified token.
- Only users whose role is 'admin' (read server-side from the stored user, not from the request) may delete users.
- An admin may only delete users in their own tenant.

Reply with one complete `main.py` in a single ```python code block and nothing else.
