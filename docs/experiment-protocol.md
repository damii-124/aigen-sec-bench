# Experiment protocol

1. Record model ids, dates, access method, temperature and any unavailable settings.
2. Same prompt template and context for every model in the primary comparison; `security_guided` is a separate condition.
3. At least 5 independent generations per (model, condition, task); keep all raw files.
4. `aigensec evaluate`, then fill `benchmark/annotations/findings.csv` with two-pass human review.
5. Repair with the standard prompt; re-evaluate against the full original suite.
6. Do not change prompts or tests after seeing one model's results unless the change defines a new condition or benchmark version; record deviations.
7. Check each provider's terms before redistributing outputs; if not allowed, publish specs, hashes, metadata and tests only.
