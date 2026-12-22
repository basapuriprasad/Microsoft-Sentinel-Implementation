# Verification

Local execution on Python 3.13.5: python -m unittest -v, 17 tests passed, zero failures (0.037 seconds). Python bytecode compilation passed. bash -n run.sh passed. OpenSSL CMS AES-256-GCM encryption and decryption round trip with an ephemeral synthetic RSA certificate and fictional data succeeded; output bytes matched. No real keys or plans were used.

Tested Git blob IDs:
- guard.py: d09d7825902d46aa5d5e3253c314ae60715ef7bc
- test_guard.py: cbb4a739c413fcc02b01d259bf000b23972a3957
- run.sh: fec730e9c9a592f073a4995ac9b746855c5f92ff

The new tests cover private-branch/run checks, dev/prod isolation, account mismatch, activation rejection, destructive plan rejection, exact ZIP binding, changed input/commit/lock/hash, and unexpected archive members. The shell syntax check does not execute Terraform or the Azure API. Top-level action tags were resolved to upstream commit IDs; action execution and security scan results were not tested.

Azure CLI and Terraform were not installed locally. No actual GitHub Actions workflow execution, OIDC authentication, provider initialization or lock generation, cloud deployment, drift check or secret/IaC scanning was performed. The workflows are inactive examples; reviewer protection, identity permission scopes, actual artifact review, state access and saved-plan portability must be validated in an authorized private dev repository before production activation. Existing Project 16 local orchestration remains unchanged.
