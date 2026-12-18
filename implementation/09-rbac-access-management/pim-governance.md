# Entra ID and PIM governance

## Human access model

Create dedicated security groups for each approved scope and function. Use owner-managed membership, documented access requests and periodic access reviews. Separate emergency identities from normal administrative groups. Azure resource role assignments are distinct from Entra directory roles and Defender unified RBAC roles.

Use one of two approved elevation patterns:
- Azure resource PIM: eligible Azure role assignment to a supported principal at the resource scope.
- PIM for Groups: an eligible user activates membership in an approved group that holds the required Azure or Defender permission. Review group type, licensing, membership restrictions and propagation.

Do not assume PIM for Azure resource roles controls Entra directory roles or Defender roles directly. Do not make the same user permanently active through another group if the intended control is eligible-only access.

## Proposed role policies

| Privilege | Maximum activation example | Controls |
|---|---|---|
| Sentinel Responder | 4 hours | MFA/authentication requirement, justification, notification; approval based on response policy |
| Sentinel Contributor | 2 hours | MFA, justification, change ticket and independent approval |
| Playbook engineer | 2 hours | MFA, justification, independent approval |
| Access administrator | 1 hour | Strong authentication, justification, independent approval and audit |

These are example policies, not existing tenant settings. Configure actual PIM role settings at the required scope; Azure resource settings are scoped per role and resource. Review Entra ID P2 or applicable ID Governance licensing and PIM for Groups eligibility.

## Implementation procedure

1. Inventory current role assignments and inherited access; resolve incompatible standing access.
2. In Entra admin center, open Identity Governance > Privileged Identity Management > Azure resources (or Groups for group membership activation).
3. Select the approved resource and role. Configure activation maximum duration, authentication, justification, approval, notifications and assignment expiration.
4. Create an eligible, time-bound assignment for the approved user/group using the supported workflow. Never use a normal permanent ARM role assignment as a substitute.
5. Test request, approval and activation with a pilot user. Refresh session/token as needed and verify actual scope.
6. Test expiry, rejected requests, out-of-scope access and group membership removal.
7. Review PIM audit, Entra audit, Azure Activity and role assignment schedules. Configure required audit export and retention.

Review role eligibility and active assignments separately. Use PIM audit reports and assignment schedules for authoritative lifecycle state; KQL is supporting evidence. Service identities normally use scoped active permissions and credential lifecycle controls rather than human interactive PIM activation.

## Joiner, mover, leaver and emergency access

Record manager and resource-owner approval for new access. Re-evaluate role scope when duties change, promptly revoke unnecessary assignments and eligible access at departure, and review guest identities. Preserve independently governed emergency access with monitored use, tested recovery and strong authentication in accordance with the organization policy. Do not rely on a single approval account.

References:
- https://learn.microsoft.com/en-us/entra/id-governance/privileged-identity-management/pim-resource-roles-configure-role-settings
- https://learn.microsoft.com/en-us/entra/id-governance/privileged-identity-management/pim-resource-roles-assign-roles
- https://learn.microsoft.com/en-us/entra/id-governance/privileged-identity-management/pim-deployment-plan
