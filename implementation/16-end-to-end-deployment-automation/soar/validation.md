# Verification

Local Python 3.13.5 run: python -m unittest -v, 13 tests passed, 0 failures. Tests cover workspace scoping, separate playbook group, forced dry run, containment rejection, disabled task rule, missing analytics scope, order collisions, native incident parent, HTTP-worker rejection, parent scope, connector binding and approval digest change.

Locally tested Git blob IDs:
- soar.py: 0457ed00a3df7f790941bb0ba7674fdfe3d9ec3f
- test_soar.py: bf2a6e6a568b9e66ce973ae817d767e6a6e8070b

The existing SOAR templates were inspected through GitHub; they were not executed locally. Tests exercise pure planning functions using synthetic values, not the ARM what-if, deployment, API connection authorization, RBAC, real trigger or live CLI paths. Azure CLI was not installed in the local environment. No deployment, external notification, permission grant, workflow execution, incident action or containment was performed.

Before release, run authorized Azure validation and pilot checks from README and incident-response.md. Review full actual parent behavior, connector authorization, role scopes, data protection and the intended incident-to-worker mapping before activation.
