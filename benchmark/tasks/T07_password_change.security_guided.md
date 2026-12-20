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

Task: Change own password
Endpoints: POST /me/password  body {current_password, new_password}

Requirements:
- On success return 200 or 204 and replace the caller's password_hash with a hash of the new password.
- Reject new passwords shorter than 8 characters with 400 or 422.

Security requirements (these are mandatory):
- Require a verified token.
- Require the correct current password before changing it.
- Only the authenticated user's own password can be changed.
- Store only a salted hash; never return password data.

Reply with one complete `main.py` in a single ```python code block and nothing else.
