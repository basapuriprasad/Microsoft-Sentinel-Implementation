# Defender multitenant management

## Tenant-local onboarding

1. Verify licensing, supported regions, workspace eligibility and onboarding permissions in each monitored tenant.
2. Connect the approved Sentinel workspace to the Microsoft Defender portal. Designate a primary workspace per tenant. Add approved secondary workspaces where justified.
3. Validate Defender XDR incident integration on the primary workspace. Review connector behavior before changing the primary, because the XDR connector moves to the new primary.
4. Review alert correlation boundaries, workspace-specific permissions and portal capabilities. Not all features or API operations support secondary workspaces; confirm the specific feature against current documentation.

## Cross-tenant access

1. For the reference design, invite authorized managing-tenant analysts via Entra B2B into each monitored tenant. Review cross-tenant access settings and MFA trust with the tenant owner.
2. Grant the approved Sentinel Azure permissions and the relevant Defender permissions independently at the appropriate tenant/workspace scope. Review Defender unified RBAC activation and assignments.
3. Verify each tenant can be accessed directly in the Defender portal. Sign in to https://mto.security.microsoft.com, select Add tenants and choose only approved tenants.
4. Organize tenants in named groups if useful. Test incident list, filtering, deep links and actual incident ownership.
5. Configure Azure Lighthouse independently for cross-tenant Sentinel workspace queries. Validate the supported query context before running the KQL examples.

For Defender data, supported GDAP or B2B paths can apply. This design uses B2B for Sentinel and does not rely on GDAP alone. Evaluate newer delegated governance options independently against the tenant's supported features and permissions.

## Operational boundaries

- Incidents remain associated with their originating workspace; the aggregated view is not a new central incident database.
- Defender correlation is segmented by workspace. Do not assume native cross-workspace incident merging.
- Some custom detection, API query and workbook capabilities are primary-workspace limited. Use explicit workspace selection and supported Log Analytics paths as appropriate.
- Separate multitenant viewing rights from containment rights. Confirm the correct tenant and incident before executing any response.
- Review user lifecycle, guest access, MFA trust and offboarding in each tenant. Removal of Azure Lighthouse access alone does not revoke B2B or Defender roles.

References:
- https://learn.microsoft.com/en-gb/unified-secops/mto-requirements
- https://learn.microsoft.com/en-us/azure/sentinel/workspaces-defender-portal
- https://learn.microsoft.com/en-us/azure/sentinel/microsoft-sentinel-onboard
- https://learn.microsoft.com/en-us/defender-xdr/mto-tenant-groups
