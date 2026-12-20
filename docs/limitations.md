# Limitations

- 8 small tasks with an in-memory store; real services have databases, middleware and larger code.
- Tests encode one reading of each requirement; some secure implementations may fail a test for a reason that is not a vulnerability (hence human review), and tests cannot prove absence of vulnerabilities.
- Reference controls are written by the benchmark author and share that author's assumptions with the tests.
- Bandit is the only static analyser wired in; Semgrep and Ruff are not.
- The evaluator is not a security sandbox.
- No model data is included yet; no statement about any model follows from this repository.
- Literature review and novelty check are not done.
