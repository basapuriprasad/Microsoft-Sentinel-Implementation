# 16 — Sentinel deployment automation

Use a customer configuration file to prepare and deploy a new Sentinel environment, reusing the modules from [Project 11](../11-terraform-sentinel-deployment/README.md). This is an orchestrated foundation with staged collection and security content, not a claim that every vendor connector can be installed without source-owner input.

```mermaid
flowchart LR
 A[Private customer JSON] --> B[Validate and render]
 B --> C[Scope and provider checks]
 C --> D[Terraform plan]
 D --> E[Human review and exact plan digest]
 E --> F[Apply approved plan]
 F --> G[Workspace and ingestion checks]
 G --> H[Connector handoffs and acceptance]
```

## Customer inputs

Copy [customer.example.json](customer.example.json) outside the repository and replace the placeholders. The required inputs are tenant and subscription IDs, unique name prefix, environment, region, Analytics retention, an existing protected remote state account/container/key, and selected optional components. Add approved existing Linux VM/Arc IDs and Entra Reader group object IDs only when needed. The state key must match sentinel/<prefix>/<environment>.tfstate. See [customer-inputs.md](customer-inputs.md).

No credentials, real customer files, state, plans or private source inventory should be committed. Use authorized Azure CLI login locally. CI deployment is a separate protected OIDC configuration; the included workflow validates only.

## Quick start

From this directory, with Python 3, Bash, Azure CLI and Terraform installed:

```bash
python -m unittest -v
# Copy customer.example.json outside Git, edit, and review.
python prepare.py /private/customer.json /private/prepared-dev
az login --tenant "$APPROVED_TENANT"
az account set --subscription "$APPROVED_SUBSCRIPTION"
bash deploy.sh plan /private/prepared-dev
# Review the entire saved plan with terraform show; record approval and exact hash.
export CHANGE_APPROVAL_REFERENCE="approved-change-reference"
bash deploy.sh apply /private/prepared-dev "$APPROVED_PLAN_SHA256"
bash verify.sh /private/prepared-dev
```

Use an exclusive deployment window, one reviewed checkout and separate prepared directories/state per customer/environment. Reuse the same protected backend key for subsequent stages in that environment, not a new blank state. The output directory must not exist before rendering. Never run apply from the example configuration. The approval-reference variable records operator intent, not approval-system authentication.

## Automation scope

| Component | Path |
|---|---|
| Resource group, workspace, Sentinel onboarding | Foundation module |
| Analytics retention and secure workspace settings | Foundation module |
| Azure Activity diagnostic settings | Optional diagnostics module |
| Linux authentication Syslog DCR and associations | Optional collection module; existing healthy AMA prerequisite |
| Sentinel Reader groups | Optional access module |
| Two Azure Activity scheduled detections | Optional analytics module, disabled unless separately selected |
| Entra, Defender XDR, Windows AMA, Palo Alto, AWS, custom API, workbooks, watchlists, SOAR | Source-specific handoffs; reuse earlier projects |
| Deployment validation | Local scope checks, plan guard, post-deployment read-only checks |

Start with foundation only. Add Activity export after verifying no overlapping exports, wait for real data, then create disabled detections and validate before enabling. Linux agent installation/Arc enrollment and other connectors remain independently approved stages. See [handoffs.md](handoffs.md), [deployment.md](deployment.md) and [validation.md](validation.md).

## Native connector and analytics extension

After the foundation, use [native Microsoft log sources and analytics](native/README.md) to configure Entra tenant diagnostics, Azure Firewall, Key Vault and Storage Blob exports, and deploy source-matched scheduled rules. Azure Activity remains Terraform-owned; Defender XDR uses the eligible Defender portal integration and separately reviewed raw event streaming. The native stage plans separately, checks existing settings and recent table data, and defaults to disabled rules.

## Content Hub and built-in analytics

Use [Content Hub deployment](content-hub/README.md) after foundation creation to discover and install reviewed solution versions, then connect approved sources and create selected scheduled rule templates based on actual data. The package and rule stages require separate approved plan digests. This supplements the native custom-rule catalog; do not deploy duplicate detections.

## SOAR deployment and incident response

Use the [SOAR deployment stage](soar/README.md) to deploy pinned notification and enrichment workers from the SOAR repository, then create scoped disabled incident automation rules with analyst tasks and optional existing native parent playbooks. Connection consent, identity permissions, parent integration and runtime activation require separate approved steps. Containment workflows are deliberately excluded from automated deployment.

## Workbooks, watchlists and monitoring

Use [monitoring deployment](monitoring/README.md) to reuse Project 12 dashboards and Project 13 health rules, import approved customer CSV watchlists, deploy a cost/usage workbook and produce a read-only ingestion estimate. Separate watchlist, workbook and disabled health-rule stages use reviewed plan digests. Live source validation, health diagnostic configuration, notification setup and rule activation remain independently approved.

## Central deployment orchestrator

Use the [central orchestrator](orchestrator/README.md) to prepare all five existing configuration sections from one private customer file, coordinate selected stages in dependency order, review exact plan digests, record approval and verification references, and generate a private HTML handover summary. Existing modules retain their scope checks and prerequisites. The controller does not run unattended applies or activate rules.

## Protected CI/CD

The [protected CI/CD templates](ci/protected/README.md) add credential-free validation, Trivy scanning, private-repository OIDC plan/apply jobs, separate protected dev/prod environments, encrypted exact-plan artifacts and refresh-only drift detection for the Terraform foundation. Activation requires a reviewed provider lock, real environment approval protections, independent identities and private customer settings. Content and SOAR stages retain the operator-driven orchestrator.
