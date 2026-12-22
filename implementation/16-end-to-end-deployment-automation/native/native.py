"""Create-only native diagnostics and scheduled rules via approved Azure CLI session."""
import argparse
import hashlib
import json
import re
import subprocess
import uuid
from pathlib import Path

ARM = 'https://management.azure.com'
DIAG = '2021-05-01-preview'
ENTRA = '2017-04-01-preview'
RULE_API = '2025-09-01'
SOURCES = {
    'firewall_ids': ('Microsoft.Network/azureFirewalls', ['AZFWNetworkRule']),
    'vault_ids': ('Microsoft.KeyVault/vaults', ['AuditEvent']),
    'blob_service_ids': ('Microsoft.Storage/storageAccounts', ['StorageRead', 'StorageWrite', 'StorageDelete']),
}
RULES = {
    'activity-policy-delete': ('AzureActivity', 'Medium', 'Azure diagnostic setting deletion', 'where OperationNameValue =~ "MICROSOFT.INSIGHTS/DIAGNOSTICSETTINGS/DELETE" | where ActivityStatusValue =~ "Success"'),
    'signin-failures': ('SigninLogs', 'Medium', 'Repeated failed sign-ins', 'where ResultType != "0" and isnotempty(UserPrincipalName) | summarize Failures=count() by UserPrincipalName, IPAddress | where Failures >= 10'),
    'entra-role-change': ('AuditLogs', 'Medium', 'Entra role assignment activity', 'where OperationName has "Add member to role" and Result =~ "success"'),
    'firewall-denies': ('AZFWNetworkRule', 'Medium', 'Repeated Azure Firewall denies', 'where Action =~ "Deny" | summarize Denies=count() by SourceIp, DestinationIp | where Denies >= 100'),
    'vault-denied': ('AZKVAuditLogs', 'Medium', 'Repeated Key Vault access forbidden', 'where HttpStatusCode == 403 | summarize Denies=count() by CallerIpAddress, _ResourceId | where Denies >= 10'),
    'blob-denied': ('StorageBlobLogs', 'Medium', 'Repeated blob access forbidden', 'where StatusCode == "403" | summarize Denies=count() by CallerIpAddress, _ResourceId | where Denies >= 10'),
    'endpoint-encoded': ('DeviceProcessEvents', 'Medium', 'Encoded PowerShell command observed', 'where FileName in~ ("powershell.exe", "pwsh.exe") and ProcessCommandLine contains "-encodedcommand"'),
    'email-phish-delivered': ('EmailEvents', 'High', 'Phishing verdict with delivered mail', 'where ThreatTypes has "Phish" and DeliveryAction =~ "Delivered"'),
}


def configuration(c, n):
    if set(n) != {'entra', 'defender_xdr', 'xdr_tables', *SOURCES, 'rules', 'enable_on_create'}:
        raise ValueError('Missing or unknown native settings')
    for key in ('entra', 'defender_xdr', 'enable_on_create'):
        if type(n[key]) is not bool:
            raise ValueError('Expected boolean')
    sub, tenant = (str(uuid.UUID(c[k])) for k in ('subscription_id', 'tenant_id'))
    if not uuid.UUID(sub).int or not uuid.UUID(tenant).int:
        raise ValueError('Placeholder scope')
    prefix = c['name_prefix'] + '-' + c['environment']
    if not re.fullmatch(r'[a-z][a-z0-9-]{2,19}-(dev|prod)', prefix):
        raise ValueError('Invalid workspace prefix')
    workspace = f'/subscriptions/{sub}/resourceGroups/rg-{prefix}-security/providers/Microsoft.OperationalInsights/workspaces/law-{prefix}-security'
    targets = []
    tables = {'AzureActivity'} if c['activity_export'] else set()
    if n['entra']:
        targets.append(('/providers/Microsoft.AADIAM', ENTRA, ['AuditLogs', 'SignInLogs']))
        tables.update(('SigninLogs', 'AuditLogs'))
    for key, (rtype, cats) in SOURCES.items():
        suffix = '/blobServices/default' if key == 'blob_service_ids' else ''
        pattern = rf'/subscriptions/{sub}/resourceGroups/[A-Za-z0-9_.()-]+/providers/{re.escape(rtype)}/[A-Za-z0-9_.-]+{suffix}'
        ids = n[key]
        if not isinstance(ids, list) or len({x.lower() for x in ids}) != len(ids):
            raise ValueError('Invalid or duplicate source IDs')
        for rid in ids:
            if not re.fullmatch(pattern, rid, re.I):
                raise ValueError('Unexpected source type or subscription')
            targets.append((rid + '/providers/Microsoft.Insights', DIAG, cats))
        if ids:
            tables.add({'firewall_ids': 'AZFWNetworkRule', 'vault_ids': 'AZKVAuditLogs', 'blob_service_ids': 'StorageBlobLogs'}[key])
    xdr = n['xdr_tables']
    if not isinstance(xdr, list) or len(set(xdr)) != len(xdr) or not set(xdr) <= {'DeviceProcessEvents', 'EmailEvents'} or (xdr and not n['defender_xdr']):
        raise ValueError('Invalid XDR raw table selection')
    tables.update(xdr)
    rules = n['rules']
    if not isinstance(rules, list) or len(set(rules)) != len(rules) or any(k not in RULES or RULES[k][0] not in tables for k in rules):
        raise ValueError('Rule requires selected source')
    if c['analytics_create'] and 'activity-policy-delete' in rules:
        raise ValueError('Avoid overlapping Project 11 diagnostics-deletion rule')
    return tenant, sub, workspace, targets


def diagnostic_operation(items, base, api, cats, workspace):
    name = 'sentinel-native-v1'
    for item in items:
        props = item['properties']
        if item['name'].lower() == name or str(props.get('workspaceId', '')).lower() == workspace.lower():
            enabled = {x.get('category') for x in props.get('logs', []) if x.get('enabled') is True}
            if (item['name'].lower() == name and str(props.get('workspaceId', '')).lower() == workspace.lower()
                    and set(cats) == enabled and not any(x.get('categoryGroup') for x in props.get('logs', []))
                    and (api == ENTRA or props.get('logAnalyticsDestinationType') == 'Dedicated')):
                continue
            raise ValueError('Existing destination or setting collision; review manually')
    if any(i['name'].lower() == name for i in items):
        return None
    props = {'workspaceId': workspace, 'logs': [{'category': cat, 'enabled': True} for cat in cats]}
    if api != ENTRA:
        props['logAnalyticsDestinationType'] = 'Dedicated'
    return {'url': f'{ARM}{base}/diagnosticSettings/{name}?api-version={api}', 'body': {'properties': props}}


def rule_operation(key, workspace, enabled):
    table, severity, title, filter_ = RULES[key]
    query = f'{table} | where TimeGenerated > ago(15m) | {filter_}'
    rid = uuid.uuid5(uuid.NAMESPACE_URL, 'sentinel-native-v1/' + key)
    props = dict(displayName='Native v1: ' + title, description='Review and tune; not proof of compromise.',
                 severity=severity, enabled=enabled, query=query, queryFrequency='PT15M', queryPeriod='PT15M',
                 triggerOperator='GreaterThan', triggerThreshold=0, suppressionEnabled=False, suppressionDuration='PT1H',
                 incidentConfiguration={'createIncident': True, 'groupingConfiguration': {'enabled': False}})
    return {'url': f'{ARM}{workspace}/providers/Microsoft.SecurityInsights/alertRules/{rid}?api-version={RULE_API}',
            'body': {'kind': 'Scheduled', 'properties': props}}


def az(*args):
    return json.loads(subprocess.check_output(['az', *args, '-o', 'json'], text=True))


def get_list(url, sub):
    data = az('rest', '--method', 'get', '--url', url, '--subscription', sub)
    if data.get('nextLink') or not isinstance(data.get('value'), list):
        raise ValueError('Incomplete list; inspect manually')
    return data['value']


def build(c, n, stage):
    tenant, sub, ws, targets = configuration(c, n)
    account = az('account', 'show')
    if account['tenantId'].lower() != tenant or account['id'].lower() != sub or account.get('environmentName') != 'AzureCloud':
        raise ValueError('Wrong Azure cloud, tenant or subscription')
    w = az('resource', 'show', '--ids', ws, '--subscription', sub)
    guid = str(uuid.UUID(w['properties']['customerId']))
    az('rest', '--method', 'get', '--subscription', sub, '--url', f'{ARM}{ws}/providers/Microsoft.SecurityInsights/onboardingStates/default?api-version=2024-03-01')
    ops = []
    if stage == 'connect':
        for base, api, cats in targets:
            items = get_list(f'{ARM}{base}/diagnosticSettings?api-version={api}', sub)
            op = diagnostic_operation(items, base, api, cats, ws)
            if op:
                ops.append(op)
    else:
        items = get_list(f'{ARM}{ws}/providers/Microsoft.SecurityInsights/alertRules?api-version={RULE_API}', sub)
        for key in n['rules']:
            table = RULES[key][0]
            count = az('monitor', 'log-analytics', 'query', '--workspace', guid, '--subscription', sub,
                       '--analytics-query', f'{table} | where TimeGenerated > ago(24h) | summarize Records=count()', '--query', '[0].Records')
            if type(count) is not int or count <= 0:
                raise ValueError('No recent workspace data: ' + table)
            op = rule_operation(key, ws, n['enable_on_create'])
            props = op['body']['properties']
            az('monitor', 'log-analytics', 'query', '--workspace', guid, '--subscription', sub,
               '--analytics-query', props['query'] + ' | take 1')
            rid = op['url'].split('/')[-1].split('?')[0]
            matches = [x for x in items if x['name'].lower() == rid.lower() or x['properties'].get('displayName') == props['displayName']]
            if matches:
                raise ValueError('Rule already exists; review/update via owned change process: ' + key)
            ops.append(op)
    return {'stage': stage, 'tenant': tenant, 'subscription': sub, 'workspace': ws, 'operations': ops,
            'xdr_portal_review_required': n['defender_xdr']}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('prepared', type=Path)
    p.add_argument('native_config', type=Path)
    p.add_argument('stage', choices=['connect', 'rules'])
    p.add_argument('--apply-digest')
    p.add_argument('--change-reference')
    args = p.parse_args()
    c = json.loads((args.prepared / 'customer.tfvars.json').read_text())
    n = json.loads(args.native_config.read_text())
    plan = build(c, n, args.stage)
    payload = json.dumps(plan, sort_keys=True, indent=2)
    digest = hashlib.sha256(payload.encode()).hexdigest()
    if args.apply_digest:
        if args.apply_digest != digest or not args.change_reference:
            raise ValueError('Plan changed or missing approval reference')
        for op in plan['operations']:
            az('rest', '--method', 'put', '--subscription', plan['subscription'], '--url', op['url'], '--body', json.dumps(op['body']))
        print('Submitted approved changes; verify actual coverage and rules.')
    else:
        print(payload)
        print('Review and approve SHA-256:', digest)


if __name__ == '__main__':
    main()
