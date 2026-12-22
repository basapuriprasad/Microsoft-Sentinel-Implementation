# Verification

Local Python unittest run: 12 tests passed, 0 failures. Tests cover selected source mapping, subscription/resource scoping, dependency checks, overlap with the Project 11 rule, diagnostic setting conflicts and no-op behavior, stable rule identity and disabled defaults.

Tested Git blob IDs:
- native.py: 45b49c7750239dc3c413142d002700cbc9d10163
- test_native.py: b69ae8cb8b88b77160543852c35fe3dcfa06c60e
- native.example.json: 1462f9bf777d8671256426ef91cb5d30fa19ac06

The Azure CLI executable was not available in the local environment. No ARM requests, Azure diagnostic settings, connector changes, raw streaming, live KQL or analytics deployment were executed. Unit tests exercise pure planning functions with synthetic inputs; they do not test Azure CLI output shape, provider validation or API payload acceptance. The live read/write runner requires authorized pilot validation. Verify API versions, existing scope, supported categories, license, source coverage, and actual analytics rule deployment before operational use.
