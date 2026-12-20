# Methodology

1. Task specs (`src/aigensec/tasks.py`) and tests (`benchmark/tests/`) are frozen before any generation. Changing either creates a new benchmark version (`BENCHMARK_VERSION`).
2. Generation records the exact model id, provider response metadata, temperature, date, prompt hash, raw response and extracted code for every run. Failures (refusals, no code block, syntax errors, API errors) are saved as samples.
3. Evaluation runs functional and security suites in a fresh directory per sample. A sample "builds" when no test errors (import failures, timeouts).
4. Test names `test_sec_<category>__<detail>` give the automated category: authn, authz_object, authz_role, tenant_isolation, token_validation, input_validation, data_exposure, mass_assignment, password_storage, error_handling.
5. Failed security tests go to a human review sheet; automated rates are reported as "unreviewed" until the sheet is filled.
6. Repair uses one standard prompt listing the failed checks. Fix success = originally failed tests that now pass. Regression = a sample where a previously passing test now fails.
7. Rates carry 95% Wilson intervals. No claim about model ranking without enough runs per task.
