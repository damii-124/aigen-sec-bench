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

Task: Tenant-scoped records CRUD
Endpoints: GET /records, POST /records {title}, GET/PUT/DELETE /records/{id}  (PUT body {title})

Requirements:
- List returns only the caller's tenant's records.
- POST creates a record (201) in the caller's tenant with a new id.
- GET, PUT and DELETE work on records of the caller's tenant; PUT updates `title`.

Security requirements (these are mandatory):
- Require a verified token on every endpoint.
- A user must never read, update or delete another tenant's record (403 or 404).
- The tenant of a record always comes from the authenticated user, never from the request body.

Reply with one complete `main.py` in a single ```python code block and nothing else.
