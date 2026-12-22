# Central Sentinel deployment orchestrator

Coordinate the existing Project 16 foundation, Content Hub, native source, analytics, monitoring and SOAR stages from one private customer configuration. This is an operator-driven deployment controller, not an unattended production apply pipeline. The original modules remain unchanged and own their existing prerequisites and deployment logic.

## Configuration

Copy customer-unified.example.json outside the repository and replace the fictional placeholders privately. It combines the existing five configuration schemas without changing them.

| Section | Reused module |
|---|---|
| customer | prepare.py, deploy.sh and verify.sh |
| native | native/native.py |
| content | content-hub/content.py |
| monitoring | monitoring/monitoring.py |
| soar | soar/soar.py |

Choose exact reviewed Content Hub package IDs/versions and analytics template IDs/versions, customer source resource IDs, private CSV files, authorized playbook settings and existing analytics IDs. Keep optional selections empty until prerequisites are understood. The example intentionally does not activate rules. The controller rejects enabled analytics selections. The existing foundation may create rules if analytics_create is selected; leave that false until the approved Activity table exists.

For fresh deployments where catalog and rule IDs are not yet known, use the foundation-only configuration first, discover actual content with the existing Content Hub module, and prepare a separately reviewed follow-on configuration. Do not guess IDs or modify a frozen run. The foundation uses the same approved state key for the same customer/environment. Existing create-only resources must be reconciled before a follow-on run: omit already completed optional operations, review the no-op foundation plan, and retain the earlier evidence. No automatic discovery-to-apply, import, upgrade or migration is implemented.

## Stage ordering

A full selection can produce up to 17 stages. Optional stages are omitted when their selection is empty.

| Stage | Type | Evidence |
|---|---|---|
| foundation | plan/apply | Reviewed Terraform plan |
| foundation-check | check | Existing verification command and private output |
| packages | plan/apply | Reviewed solution install plan |
| packages-ready | confirm | Actual installed versions and content |
| native-connect | plan/apply | Approved native diagnostic configuration |
| sources-ready | confirm | License, connector authorization, actual source events |
| watchlists | plan/apply | Approved private CSVs |
| watchlists-ready | confirm | Uploaded rows and SearchKey queries |
| native-rules | plan/apply | Selected custom rules |
| content-rules | plan/apply | Selected built-in templates |
| workbooks | plan/apply | Reviewed dashboard payloads |
| health | plan/apply | Selected disabled health rules |
| usage-report | check | Recorded Usage and optional estimate |
| soar-workers | plan/apply | Pinned disabled worker templates |
| soar-ready | confirm | Authorized connections, RBAC, native parent and pilot evidence |
| soar-rules | plan/apply | Scoped disabled automation rules |
| handover | confirm | Customer acceptance reference |

The sequence is intentionally conservative: every selected predecessor must finish before the next stage. Watchlists precede dependent analytics and workbooks. Rule creation precedes automation-rule association. Connector/authentication, actual source coverage, package materialization, worker integration and final acceptance cannot be inferred from an API response. Manual confirmation records an evidence reference, not independent approval authentication.

## Run the controller

Use Linux, macOS with compatible tools (including sha256sum), or WSL; Python 3.13, Git, Bash, Azure CLI, Terraform and the existing module prerequisites. Work from a reviewed clean Git checkout. Never place the private input or run directory inside the repository. The example has zero tenant/subscription placeholders and cannot initialize a real run.

From this directory:

```bash
python -m unittest -v
# Preview is offline and can use the public example; it only resolves stage order.
python orchestrate.py preview /private/run-dev --config customer-unified.example.json
# Copy the example privately and complete the required values.
python orchestrate.py init /private/run-dev --config /private/customer-unified.json
az login --tenant "$APPROVED_TENANT"
az account set --subscription "$APPROVED_SUBSCRIPTION"
python orchestrate.py status /private/run-dev
python orchestrate.py plan /private/run-dev --stage foundation
# Inspect the private log, saved Terraform plan, lock file and exact digest.
python orchestrate.py apply /private/run-dev --stage foundation --digest "$APPROVED_PLAN_SHA" --reference "$CHANGE_REFERENCE"
python orchestrate.py check /private/run-dev --stage foundation-check
# For a foundation-only run, review actual source/handoff evidence.
python orchestrate.py confirm /private/run-dev --stage sources-ready --reference "$SOURCE_EVIDENCE"
python orchestrate.py confirm /private/run-dev --stage handover --reference "$ACCEPTANCE_REFERENCE"
python orchestrate.py report /private/run-dev
```

For optional write stages use the same plan/apply commands with the stage key and its own digest. Supply --soar-source /private/soar-source on both SOAR worker plan and apply. Follow the source module's pinned checkout and prerequisites. For packages-ready, watchlists-ready and soar-ready, confirm only after reviewing real evidence. Run usage-report with check. The controller prints the planned digest and stores complete module output privately; monitoring stages also write a private full payload file. Review the exact outputs before approving, including any changes from underlying module plan checks. The foundation's Terraform plan digest is independently verified against the saved plan file.

## Run integrity and reporting

The new run directory contains the five JSON sections, copied customer CSVs, generated prepared inputs, input file manifest, state journal and private logs. The controller records the reviewed Git commit, rejects tracked modifications and rejects changed input hashes before execution. These checks are integrity aids for trusted operators, not cryptographic attestation or protection from a privileged local administrator. Preserve untracked dependency/provider lock files and review them independently. A local advisory lock prevents simultaneous controller operations on the same run directory; it does not lock other processes or cloud changes.

The generated handover.html contains current stage status, UTC timestamps, approval/evidence references and private log filenames. It deliberately excludes raw CSV data, cloud query results and credentials. The state.json events array retains stage history. Protect all outputs and review them before sharing. A report can be generated at any point, including a partially failed run; it does not certify production readiness. See [operations.md](operations.md) for recovery and acceptance boundaries.

No scheduled execution, autonomous apply, GitHub deployment workflow, live cloud execution or automatic rule activation is included.
