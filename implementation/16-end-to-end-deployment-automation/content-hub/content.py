"""Scoped Content Hub package and scheduled template planner."""
import argparse
import hashlib
import json
import re
import subprocess
import uuid
from pathlib import Path
from urllib.parse import urlsplit

API = '2025-09-01'
ARM = 'https://management.azure.com'
TABLES = {'AzureActivity', 'SigninLogs', 'AuditLogs', 'AADNonInteractiveUserSignInLogs', 'AZFWNetworkRule', 'AZFWApplicationRule', 'AZKVAuditLogs', 'StorageBlobLogs', 'DeviceProcessEvents', 'DeviceNetworkEvents', 'EmailEvents', 'DeviceLogonEvents', 'OfficeActivity', 'SecurityEvent', 'Syslog', 'CommonSecurityLog', 'AWSCloudTrail'}
COPY = ('displayName', 'description', 'severity', 'query', 'queryFrequency', 'queryPeriod', 'triggerOperator', 'triggerThreshold', 'tactics', 'techniques', 'entityMappings', 'customDetails', 'alertDetailsOverride', 'eventGroupingSettings')


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def workspace(c):
    tenant, sub = (str(uuid.UUID(c[k])) for k in ('tenant_id', 'subscription_id'))
    prefix, env = c['name_prefix'], c['environment']
    if not uuid.UUID(tenant).int or not uuid.UUID(sub).int or not re.fullmatch(r'[a-z][a-z0-9-]{2,19}', prefix) or env not in ('dev', 'prod'):
        raise ValueError('Invalid scope')
    name = f'{prefix}-{env}-security'
    return tenant, sub, f'/subscriptions/{sub}/resourceGroups/rg-{name}/providers/Microsoft.OperationalInsights/workspaces/law-{name}'


def lookup(items, key):
    matches = [i for i in items if i['name'].lower() == key.lower()]
    if len(matches) != 1:
        raise ValueError('Expected one catalog item: ' + key)
    return matches[0]


def package_op(base, selected, catalog, installed):
    key, version = selected['id'], selected['version']
    if not re.fullmatch(r'[A-Za-z0-9_.-]{1,200}', key) or not re.fullmatch(r'\d+\.\d+\.\d+', version):
        raise ValueError('Use exact package ID and version')
    p = lookup(catalog, key)['properties']
    if p['version'] != version or p['contentKind'] != 'Solution' or p['contentId'] != key:
        raise ValueError('Package identity/version changed or unsupported kind')
    for item in installed:
        q = item['properties']
        if item['name'].lower() == key.lower() or q.get('contentId') == key:
            if q.get('installedVersion') == version:
                return None
            raise ValueError('Existing different version; use separate upgrade review')
    body = {k: p[k] for k in ('contentId', 'contentProductId', 'contentKind', 'version', 'displayName')}
    return {'url': f'{base}/contentPackages/{key}?api-version={API}', 'body': {'properties': body}}


def rule_op(base, selected, templates, existing, approved_tables):
    key = str(uuid.UUID(selected['id']))
    t = lookup(templates, key)
    p = t['properties']
    if t['kind'] != 'Scheduled' or p.get('status') not in ('Available', 'Installed') or p.get('version') != selected['version'] or not re.fullmatch(r'\d+\.\d+\.\d+', selected['version']):
        raise ValueError('Unsupported template or version changed')
    required = p.get('requiredDataConnectors') or []
    tables = {table for source in required for table in source.get('dataTypes', [])}
    if not required or any(not source.get('dataTypes') for source in required) or not tables or not tables <= approved_tables:
        raise ValueError('Required tables not explicitly approved')
    if selected['enabled'] not in (True, False) or type(selected['enabled']) is not bool:
        raise ValueError('Enabled must be boolean')
    rid = str(uuid.uuid5(uuid.NAMESPACE_URL, 'sentinel-content-v1/' + key))
    for item in existing:
        q = item['properties']
        if item['name'].lower() == rid or str(q.get('alertRuleTemplateName', '')).lower() == key or str(q.get('displayName', '')).casefold() == p['displayName'].casefold() or q.get('query') == p['query']:
            raise ValueError('Possible duplicate rule; review existing content')
    props = {k: p[k] for k in COPY if p.get(k) is not None}
    for field in ('displayName', 'severity', 'query', 'queryFrequency', 'queryPeriod', 'triggerOperator', 'triggerThreshold'):
        if field not in props:
            raise ValueError('Missing scheduled template field: ' + field)
    props.update(alertRuleTemplateName=key, templateVersion=p['version'], enabled=selected['enabled'], suppressionEnabled=False, suppressionDuration='PT1H', incidentConfiguration={'createIncident': True, 'groupingConfiguration': {'enabled': False}})
    return {'url': f'{base}/alertRules/{rid}?api-version={API}', 'body': {'kind': 'Scheduled', 'properties': props}}, sorted(tables)


def az(*args):
    return json.loads(subprocess.check_output(['az', *args, '-o', 'json'], text=True))


def list_items(base, collection, sub):
    path = urlsplit(base + '/' + collection).path
    url = f'{base}/{collection}?api-version={API}'
    items, seen = [], set()
    while url:
        parsed = urlsplit(url)
        if parsed.scheme != 'https' or parsed.netloc != 'management.azure.com' or parsed.path.lower() != path.lower() or url in seen:
            raise ValueError('Unexpected or cyclic pagination URL')
        seen.add(url)
        page = az('rest', '--method', 'get', '--url', url, '--subscription', sub)
        items.extend(page['value'])
        url = page.get('nextLink')
    return items


def build(c, cfg, stage):
    tenant, sub, ws = workspace(c)
    account = az('account', 'show')
    if account['tenantId'].lower() != tenant or account['id'].lower() != sub or account.get('environmentName') != 'AzureCloud':
        raise ValueError('Wrong Azure account scope')
    w = az('resource', 'show', '--ids', ws, '--subscription', sub)
    guid = str(uuid.UUID(w['properties']['customerId']))
    base = ARM + ws + '/providers/Microsoft.SecurityInsights'
    az('rest', '--method', 'get', '--url', base + '/onboardingStates/default?api-version=2024-03-01', '--subscription', sub)
    if stage == 'discover':
        return {kind: [{'id': i['name'], **{k: i['properties'].get(k) for k in fields}, 'kind': i.get('kind')} for i in list_items(base, kind, sub)] for kind, fields in [('contentProductPackages', ('displayName', 'version', 'contentKind', 'support')), ('contentPackages', ('displayName', 'installedVersion')), ('alertRuleTemplates', ('displayName', 'version', 'status', 'requiredDataConnectors'))]}
    if set(cfg) != {'packages', 'templates', 'approved_tables'}:
        raise ValueError('Unexpected configuration fields')
    tables = set(cfg['approved_tables'])
    if not tables <= TABLES:
        raise ValueError('Unsupported table selection')
    ops = []
    selection = cfg['packages' if stage == 'packages' else 'templates']
    if len({x['id'].lower() for x in selection}) != len(selection):
        raise ValueError('Duplicate selection')
    if stage == 'packages':
        catalog = list_items(base, 'contentProductPackages', sub)
        installed = list_items(base, 'contentPackages', sub)
        for selected in selection:
            op = package_op(base, selected, catalog, installed)
            if op:
                ops.append(op)
    else:
        templates = list_items(base, 'alertRuleTemplates', sub)
        existing = list_items(base, 'alertRules', sub)
        for selected in selection:
            op, required = rule_op(base, selected, templates, existing, tables)
            for table in required:
                count = az('monitor', 'log-analytics', 'query', '--workspace', guid, '--subscription', sub, '--analytics-query', f'{table} | where TimeGenerated > ago(24h) | summarize Records=count()', '--query', '[0].Records')
                if type(count) is not int or count <= 0:
                    raise ValueError('No recent data: ' + table)
            subprocess.run(['az', 'monitor', 'log-analytics', 'query', '--workspace', guid, '--subscription', sub, '--analytics-query', op['body']['properties']['query'], '--timespan', op['body']['properties']['queryPeriod'], '-o', 'none'], check=True)
            ops.append(op)
            existing.append({'name': op['url'].split('/')[-1].split('?')[0], 'properties': op['body']['properties']})
    return {'tenant': tenant, 'subscription': sub, 'workspace': ws, 'stage': stage, 'operations': ops}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prepared', type=Path)
    parser.add_argument('config', type=Path)
    parser.add_argument('stage', choices=['discover', 'packages', 'rules'])
    parser.add_argument('--apply-digest')
    parser.add_argument('--change-reference')
    a = parser.parse_args()
    plan = build(json.loads((a.prepared / 'customer.tfvars.json').read_text()), json.loads(a.config.read_text()), a.stage)
    if a.apply_digest:
        if a.stage == 'discover' or a.apply_digest != digest(plan) or not a.change_reference:
            raise ValueError('Changed plan or missing approval')
        for op in plan['operations']:
            az('rest', '--method', 'put', '--subscription', plan['subscription'], '--url', op['url'], '--body', json.dumps(op['body']))
        print('Submitted approved changes; rediscover and verify actual content.')
    else:
        print(json.dumps(plan, indent=2))
        if a.stage != 'discover':
            print('Review SHA-256:', digest(plan))


if __name__ == '__main__':
    main()
