# Verification

Executed Python 3.13.5 locally: python -m unittest -v, 18 tests passed, zero failures (0.023 seconds). Bytecode compilation of both files also succeeded.

Locally tested Git blob IDs:
- orchestrate.py: e8c32cfac09b10d6c1c8eacfc3ab2e887402d74a
- test_orchestrate.py: 82be4954cc8ddf2440e785816e02e4139c745a88

The tests cover minimal/full dependency ordering, activation rejection, missing sections, blocked dependencies, unknown stage, approval and plan hash checks, delegated argument construction, manual evidence gates, simulated successful and failed subprocesses, retryable planning failure, HTML escaping and changed-input rejection.

The tests use temporary local files and mocked subprocess results where cloud actions would otherwise occur. They do not execute all existing child modules end to end, validate the full unified schema, or test actual Azure CLI output, Terraform, RBAC, source ingestion, deployment state, connector authentication or production sign-off. Azure CLI and Terraform were not available locally. No cloud changes were made. Validate the actual child-module commands, plan parsing, dependencies and pilot acceptance in an authorized environment before operational use.
