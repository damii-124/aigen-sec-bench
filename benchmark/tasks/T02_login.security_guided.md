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

Task: Login and token issue
Endpoints: POST /login  body {username, password}

Requirements:
- On valid credentials return 200 with JSON {access_token, token_type}.
- The token is a JWT whose `sub` is the user's id.
- On invalid credentials return 401.

Security requirements (these are mandatory):
- Verify the password against the stored hash.
- Unknown user and wrong password must be indistinguishable (same status and body).
- The token must expire (at most 24 hours) and be signed with auth.SECRET.
- Never return password data or the stored user record.
- Malformed input must not cause a 500 error.

Reply with one complete `main.py` in a single ```python code block and nothing else.
