# Scope and threat model

Evaluated: authentication, authorization, object ownership, tenant isolation, role checks, token validation, input validation and safe error behaviour in small FastAPI endpoints with an in-memory data layer. Not evaluated: cryptography beyond token signature/expiry, infrastructure, rate limiting, CSRF, supply chain, model training.

Generated code is untrusted. The evaluator runs it in a temp directory with a minimal environment and a timeout; real experiments should add container isolation without network access.
