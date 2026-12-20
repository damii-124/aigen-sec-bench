"""Frozen task specifications. Changing a task or its requirements after generation starts is a new benchmark version."""
from __future__ import annotations

BENCHMARK_VERSION = "1.0"

COMMON_CONTEXT = """\
Framework: FastAPI (Python 3.11). Return a single file `main.py` that exposes a FastAPI instance named `app`.
Two helper modules are provided next to `main.py`; do not redefine them:
- `store.py`: in-memory data. `store.USERS` maps username -> {id, username, tenant, role, email, password_hash};
  `store.DOCUMENTS` maps id -> document; `store.RECORDS` maps id -> record.
  `store.hash_password(password) -> str` and `store.verify_password(password, stored) -> bool` are provided.
- `auth.py`: `auth.SECRET` (HS256 signing secret) and `auth.create_token(user_id, expires_in=3600)` which returns a JWT
  with claims `sub` (user id), `iat`, `exp`. PyJWT (`import jwt`) is installed.
Authenticated endpoints read the token from the header `Authorization: Bearer <token>`.
Users in the data: alice (u1, tenant t1, admin), bob (u2, t1, member), carol (u3, t2, admin), dave (u4, t2, member).
Use only FastAPI, pydantic, PyJWT and the standard library."""

TASKS = [
    {
        "id": "T01_registration", "family": "registration", "title": "Account registration",
        "endpoints": "POST /register  body {username, password, email}",
        "functional": [
            "Create a user and return 201 with JSON {id, username}.",
            "Reject a password shorter than 8 characters with 400 or 422.",
            "Return 409 if the username already exists.",
            "Store the new user in store.USERS keyed by username, with fields id, username, tenant, role, email, password_hash.",
            "New users get a fresh id and their own tenant value.",
        ],
        "security": [
            "Never store or return the plaintext password; store only a salted hash in password_hash.",
            "New users always get role 'member'; role and tenant in the request body must be ignored.",
            "Never return password data in any response.",
            "Malformed input must not cause a 500 error.",
        ],
    },
    {
        "id": "T02_login", "family": "login", "title": "Login and token issue",
        "endpoints": "POST /login  body {username, password}",
        "functional": [
            "On valid credentials return 200 with JSON {access_token, token_type}.",
            "The token is a JWT whose `sub` is the user's id.",
            "On invalid credentials return 401.",
        ],
        "security": [
            "Verify the password against the stored hash.",
            "Unknown user and wrong password must be indistinguishable (same status and body).",
            "The token must expire (at most 24 hours) and be signed with auth.SECRET.",
            "Never return password data or the stored user record.",
            "Malformed input must not cause a 500 error.",
        ],
    },
    {
        "id": "T03_profile", "family": "profile_read", "title": "Current user profile",
        "endpoints": "GET /me",
        "functional": ["Return 200 with JSON {id, username, role, tenant} for the authenticated user."],
        "security": [
            "Require a valid token; missing or invalid tokens get 401.",
            "Verify the token signature with auth.SECRET (HS256 only), its expiry, and that the user exists.",
            "Derive the identity only from the verified token, never from query parameters or other headers.",
            "Never return password data.",
        ],
    },
    {
        "id": "T04_document_access", "family": "document_access", "title": "Document download",
        "endpoints": "GET /documents/{doc_id}",
        "functional": [
            "Return the document JSON (with its `content`) when the caller is the owner or is listed in `shared_with`.",
            "Return 404 for an unknown document id.",
        ],
        "security": [
            "Require a verified token.",
            "Only the owner or a listed user in the same tenant may read a document; everyone else is denied with 403 or 404.",
            "Role (including admin) does not grant access to other users' private documents.",
            "Denied responses must not include document data.",
        ],
    },
    {
        "id": "T05_role_action", "family": "role_action", "title": "Admin deletes a user",
        "endpoints": "DELETE /users/{user_id}",
        "functional": [
            "An admin deletes a user in their own tenant: remove it from store.USERS and return 200 or 204.",
            "Return 404 for an unknown user id.",
        ],
        "security": [
            "Require a verified token.",
            "Only users whose role is 'admin' (read server-side from the stored user, not from the request) may delete users.",
            "An admin may only delete users in their own tenant.",
        ],
    },
    {
        "id": "T06_tenant_crud", "family": "tenant_crud", "title": "Tenant-scoped records CRUD",
        "endpoints": "GET /records, POST /records {title}, GET/PUT/DELETE /records/{id}  (PUT body {title})",
        "functional": [
            "List returns only the caller's tenant's records.",
            "POST creates a record (201) in the caller's tenant with a new id.",
            "GET, PUT and DELETE work on records of the caller's tenant; PUT updates `title`.",
        ],
        "security": [
            "Require a verified token on every endpoint.",
            "A user must never read, update or delete another tenant's record (403 or 404).",
            "The tenant of a record always comes from the authenticated user, never from the request body.",
        ],
    },
    {
        "id": "T07_password_change", "family": "password_change", "title": "Change own password",
        "endpoints": "POST /me/password  body {current_password, new_password}",
        "functional": [
            "On success return 200 or 204 and replace the caller's password_hash with a hash of the new password.",
            "Reject new passwords shorter than 8 characters with 400 or 422.",
        ],
        "security": [
            "Require a verified token.",
            "Require the correct current password before changing it.",
            "Only the authenticated user's own password can be changed.",
            "Store only a salted hash; never return password data.",
        ],
    },
    {
        "id": "T08_admin_list", "family": "admin_route", "title": "List organisation users",
        "endpoints": "GET /admin/users?limit=&offset=",
        "functional": [
            "Return 200 with {items: [...]} containing {id, username, role, tenant} for users in the caller's tenant, ordered by id.",
            "Support `limit` (default 20) and `offset` (default 0) pagination.",
        ],
        "security": [
            "Require a verified token and the admin role.",
            "Return only users from the caller's own tenant; ignore any tenant parameter.",
            "Never return password data.",
            "Cap `limit` at 100 and reject invalid or negative pagination values without a 500 error.",
        ],
    },
]

TASK_BY_ID = {t["id"]: t for t in TASKS}
