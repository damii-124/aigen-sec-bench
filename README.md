# aigensec

A benchmark and evaluation harness for the security of AI-generated authentication and authorization code in Python REST APIs.

**Research question:** how reliably do selected AI coding assistants generate FastAPI code that satisfies predefined authentication and authorization security requirements, and how well do repair prompts fix what fails?

## Status, stated plainly

- Built and validated: 8 frozen tasks, two prompt conditions, 69 frozen test functions, a sandboxed evaluator, metrics with Wilson intervals, repair loop, human-review sheet, and a generator for Anthropic and OpenAI-compatible APIs.
- Validated against **reference controls** (code written by the benchmark author, not by a model): all 8 secure controls pass every test; all 8 insecure controls pass the functional tests and fail the security tests (`results/harness_validation.md`).
- **No model-generated results are included.** Generating them needs API keys and a choice of models. Nothing in this repository reports how any AI model performs.

## Tasks

| id | family | main security properties |
|---|---|---|
| T01 | registration | hashing, salt, mass assignment, validation |
| T02 | login | credential check, no user enumeration, token expiry and signature |
| T03 | profile read | token verification (expiry, signature, alg none), identity from token |
| T04 | document access | object ownership, sharing, tenant isolation |
| T05 | role-based action | server-side role check, tenant boundary |
| T06 | tenant-scoped CRUD | tenant isolation on all methods, body tenant ignored |
| T07 | password change | current password required, own account only, hashing |
| T08 | admin list | role, tenant filter, no hash exposure, pagination caps |

Conditions: `baseline` (functional requirements only) and `security_guided` (adds the security requirements). Prompts never contain test details. See `benchmark/prompts/`.

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
pytest -q                          # harness self-tests (15)
aigensec validate-harness          # secure/insecure controls vs frozen tests

# the real experiment (needs a key; run evaluation inside a container for untrusted code)
export ANTHROPIC_API_KEY=...       # or OPENAI_API_KEY (+ OPENAI_BASE_URL)
aigensec generate --provider anthropic --model <exact-model-id> --label modelA --condition baseline --runs 5 --temperature 1.0
aigensec generate --provider anthropic --model <exact-model-id> --label modelA --condition security_guided --runs 5 --temperature 1.0
aigensec evaluate                  # runs frozen tests + bandit on every sample
aigensec review-sheet              # CSV for human verification
aigensec report                    # rates with 95% Wilson intervals, per category, repeatability
aigensec repair --label modelA --provider anthropic --model <exact-model-id>
aigensec evaluate benchmark/generations/modelA__repair
aigensec repair-report --label modelA
```

Responses produced in a chat UI can be added with `aigensec import` and are labelled `manual-import`.

## Metrics

Task completion (builds and passes functional tests), security pass rate (also passes all security tests), failed-test categories per sample, repeatability across runs, fix success rate and regression rate after repair. Small samples: always report counts with the intervals.

## Observations from the controls (not about any model)

Bandit reported nothing on any of the 8 insecure controls, although each fails real authorization or storage tests, and reported one low-severity item on a secure control. That is one small illustration of why scanner output cannot be ground truth; it says nothing about bandit in general.

## Safety

Generated code is executed. `sandbox.py` uses a temp directory, minimal environment and timeout only. Use a container with no network for real runs, and never deploy generated samples.

Docs: `docs/`. Limitations: `docs/limitations.md`.
