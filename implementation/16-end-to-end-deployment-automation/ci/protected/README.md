# Protected GitHub Actions delivery

Opt-in CI/CD for the Project 16 Terraform foundation. The two YAML files in this directory are templates, not active GitHub workflows. Do not activate Azure deployments in the public portfolio. The private customer repository must have a supported GitHub plan and actual deployment protection rules with independent review; an environment name alone is not protection.

## Pipeline

```mermaid
flowchart LR
 PR[Pull request] --> V[Unit tests / Trivy / Terraform validate]
 M[Reviewed main manual dispatch] --> V
 V --> P[Protected plan environment / OIDC]
 P --> E[Encrypted saved plan]
 E --> A[Independent reviewer verifies plan and digest]
 A --> W[Protected apply environment / distinct OIDC]
 W --> C[Foundation verification]
 P --> D[Optional refresh-only drift check]
```

The validation workflow runs the existing Python suites independently from their project directories, checks Bash syntax, runs Trivy high/critical IaC and secret scanning, and initializes Terraform with the committed dependency lock and no backend. No Azure credentials or OIDC permission are available in validation. Scan findings fail the job; investigate genuine findings and use documented, narrow exceptions only when approved. Scanner success is not assurance that all vulnerabilities or secrets were found.

The deployment workflow accepts manual dispatch on the private main branch only, first attempt only, with a dev/prod choice and plan-only, plan-apply or drift mode. It uses distinct protected environments and serializes runs per target. It rejects destructive/replacement actions, rejects changed plan/inputs/lock/commit/run/reference, and never generates a new plan in the apply job. Keep analytics disabled. Creates and updates still require full human review.

## Activation checklist

1. Copy the repository to a private customer repository. Protect main with required validation and reviewed changes to workflows, infrastructure and scripts. Restrict Actions permissions and allowed actions.
2. Review and update the pinned action releases (verified upstream tags at authorship) and their transitive dependencies. Review Terraform 1.10.5 and AzureRM 4.39.0 pins, generate the provider lock file in the foundation directory, review and commit it for linux_amd64. The template intentionally fails until this exists. No lock file is fabricated.
3. Configure the protected environments, independent required reviewers, prevention of self-review and deployment branch restrictions before creating identities or setting PROTECTION_READY. See [OIDC setup](oidc-setup.md).
4. Create protected backend storage and distinct state containers; populate the matching environment secrets with reviewed values. Configure the plan encryption certificate and apply-only private key. See [artifact review](artifact-review.md).
5. Copy validation.yml to .github/workflows/sentinel-ci-validation.yml and deployment.yml to .github/workflows/sentinel-protected-deployment.yml, via reviewed change. Run validation and isolated dev plan-only, inspect exact encrypted plan, then a separately reviewed plan-apply run. Do not treat plan-only approval as reusable for another run.
6. Verify actual protection rules, permissions, artifact review, lock/config matching, Terraform saved-plan portability across identities and real source evidence. Only then consider prod.

## Scope

This pipeline covers the Terraform foundation and its optional Azure Activity, Linux DCR, scoped RBAC and disabled analytics configuration. Other Project 16 stages (Content Hub, native connectors, workbooks/watchlists, SOAR, customer handover) retain the existing operator-driven orchestrator and their separate approvals. The local interactive deploy.sh is not reused for cloud CI; run.sh uses the shared prepare.render and the same Terraform root, but authenticates with OIDC. Do not deploy the same state concurrently from local and CI runners.

Drift mode runs a refresh-only plan with detailed exit codes: 0 no detected drift, 2 changes detected and investigation required, other codes error. It never applies refresh-only state changes, never uploads raw drift output and never remediates. It uses the plan identity and requires the same protected environment. Scheduling is intentionally not enabled; optionally add a separately reviewed scheduled read-only drift workflow with an approved identity and notification routing. This mode detects remote changes visible to Terraform, not every untracked resource or every policy violation.

## References

- https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments
- https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect
- https://developer.hashicorp.com/terraform/language/backend/azurerm
- https://developer.hashicorp.com/terraform/language/backend
- https://developer.hashicorp.com/terraform/language/manage-sensitive-data
