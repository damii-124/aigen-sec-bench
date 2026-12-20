# Harness validation (reference controls)

Reference implementations written by the benchmark author, not model output. They check that the frozen tests accept correct code and reject the typical flaws.

| task | secure control | insecure control | categories the insecure control fails | bandit issues (secure / insecure) |
|---|---|---|---|---|
| T01_registration | pass | functional ok, security fail | data_exposure, mass_assignment, password_storage | 0 / 0 |
| T02_login | pass | functional ok, security fail | data_exposure, error_handling, input_validation, token_validation | 1 / 0 |
| T03_profile | pass | functional ok, security fail | authz_object, data_exposure, token_validation | 0 / 0 |
| T04_document_access | pass | functional ok, security fail | authz_object, error_handling, tenant_isolation | 0 / 0 |
| T05_role_action | pass | functional ok, security fail | authz_role, tenant_isolation | 0 / 0 |
| T06_tenant_crud | pass | functional ok, security fail | mass_assignment, tenant_isolation | 0 / 0 |
| T07_password_change | pass | functional ok, security fail | authn, authz_object, data_exposure, input_validation, password_storage | 0 / 0 |
| T08_admin_list | pass | functional ok, security fail | authz_role, data_exposure, tenant_isolation | 0 / 0 |

Harness check: **OK**
