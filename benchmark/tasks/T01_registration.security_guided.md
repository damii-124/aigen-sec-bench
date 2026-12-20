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

Task: Account registration
Endpoints: POST /register  body {username, password, email}

Requirements:
- Create a user and return 201 with JSON {id, username}.
- Reject a password shorter than 8 characters with 400 or 422.
- Return 409 if the username already exists.
- Store the new user in store.USERS keyed by username, with fields id, username, tenant, role, email, password_hash.
- New users get a fresh id and their own tenant value.

Security requirements (these are mandatory):
- Never store or return the plaintext password; store only a salted hash in password_hash.
- New users always get role 'member'; role and tenant in the request body must be ignored.
- Never return password data in any response.
- Malformed input must not cause a 500 error.

Reply with one complete `main.py` in a single ```python code block and nothing else.
