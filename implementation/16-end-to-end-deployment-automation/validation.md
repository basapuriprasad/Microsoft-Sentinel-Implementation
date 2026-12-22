# Verification

Executed locally using Python 3.13.5: python -m unittest -v, 13 tests passed, 0 failures. Bash syntax checks passed for deploy.sh and verify.sh. The tests exercise pure configuration rendering and plan action filtering, not cloud execution.

Locally tested Git blob IDs:
- prepare.py: 7fe88549480590c6d82041dd21fc31de7e970b34
- test_prepare.py: d18de1ac377431ae582e14adf4dc7e3d00ce136c
- customer.example.json: 20c7ba9acc621e8d389c002e3171884358e00e44
- deploy.sh: 374e986f01b102b237c1e0259245a29f149b7131
- verify.sh: 80f95fa40ff2c34d8b43ba4eaa28351ceb1e6141

Azure CLI and Terraform were unavailable locally. No provider initialization/validation, deployment, authentication, state access, live queries, connector setup, CI execution or actual acceptance test was performed. The workflow is inactive. Before use, complete the dependency lock, Terraform validation, approved test plan and pilot; capture actual source and coverage evidence before enabling production rules.
