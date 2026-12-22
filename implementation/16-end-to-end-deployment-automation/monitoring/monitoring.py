"""Create-only Sentinel monitoring content planner; Azure CLI is needed for live stages."""
import argparse
import copy
import csv
import hashlib
import io
import json
import math
import os
import re
import subprocess
import tempfile
import uuid
from pathlib import Path

ARM = 'https://management.azure.com'
API = '2025-09-01'
ALIASES = {
    'vip-users': ('UserPrincipalName', 'BusinessRole', 'Owner'),
    'critical-assets': ('AssetName', 'Criticality', 'Owner'),
    'expected-ama': ('ResourceId', 'HostLabel'),
    'firewall-inventory': ('DeviceName', 'Site', 'Owner'),
    'monitored-ips': ('IPAddress', 'Reason', 'Owner'),
    'health-expected-sources': ('SourceKey', 'SourceType', 'Enabled', 'MaxSilenceMinutes', 'Owner'),
}
DASHBOARDS = {
    'soc-operations': ('SecurityIncident SecurityAlert', ''),
    'executive-security': ('SecurityIncident Usage', ''),
    'ingestion-health': ('Usage Heartbeat SecurityEvent SentinelHealth', 'expected-ama'),
    'identity-monitoring': ('SigninLogs AuditLogs', 'vip-users'),
    'firewall-monitoring': ('CommonSecurityLog AZFWNetworkRule', 'firewall-inventory monitored-ips'),
    'cost-usage': ('Usage', ''),
}
HEALTH = {
    'connector-failure': ('SentinelHealth', ''),
    'ama-heartbeat-missing': ('Heartbeat', 'AMA'),
    'palo-alto-silent': ('CommonSecurityLog', 'CEF'),
    'aws-cloudtrail-silent': ('AWSCloudTrail', 'AWS'),
    'ingestion-latency': ('SecurityEvent', ''),
    'dcr-errors': ('DCRLogErrors', ''),
    'cef-volume-anomaly': ('CommonSecurityLog', ''),
}
USAGE = 'Usage | where TimeGenerated >= startofday(ago(7d)) and TimeGenerated < startofday(now()) | where IsBillable == true | summarize GB=sum(Quantity)/1000.0 by Day=bin(TimeGenerated,1d), DataType | order by Day asc'


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def scope(c):
    tenant, sub = (str(uuid.UUID(c[k])) for k in ('tenant_id', 'subscription_id'))
    prefix, env = c['name_prefix'], c['environment']
    if not uuid.UUID(tenant).int or not uuid.UUID(sub).int or not re.fullmatch(r'[a-z][a-z0-9-]{2,19}', prefix) or env not in ('dev', 'prod'):
        raise ValueError('Invalid customer scope')
    label = f'{prefix}-{env}-security'
    rg = f'/subscriptions/{sub}/resourceGroups/rg-{label}'
    return tenant, sub, rg, rg + '/providers/Microsoft.OperationalInsights/workspaces/law-' + label


def csv_rows(alias, raw):
    fields = ALIASES[alias]
    if len(raw.encode('utf-8')) > 500_000:
        raise ValueError('CSV exceeds this template limit')
    reader = csv.DictReader(io.StringIO(raw, newline=''), strict=True)
    if tuple(reader.fieldnames or []) != fields:
        raise ValueError('CSV header mismatch: ' + alias)
    rows = list(reader)
    if not rows:
        raise ValueError('Empty watchlist')
    keys = set()
    for row in rows:
        if set(row) != set(fields) or any(v is None or not v.strip() or v != v.strip() or any(ord(x) < 32 for x in v) for v in row.values()):
            raise ValueError('Blank, malformed or untrimmed CSV field')
        key = row[fields[0]].casefold()
        if key in keys:
            raise ValueError('Duplicate normalized search key')
        keys.add(key)
        if alias == 'health-expected-sources':
            kind, enabled, minutes = row['SourceType'], row['Enabled'], row['MaxSilenceMinutes']
            minimum = {'AMA': 10, 'CEF': 15, 'AWS': 60}.get(kind)
            if minimum is None or enabled not in ('true', 'false') or not minutes.isdecimal() or not minimum <= int(minutes) <= 1440:
                raise ValueError('Invalid inventory type, flag or silence threshold')
            if kind == 'AMA' and not re.fullmatch(r'/subscriptions/[0-9a-f-]{36}/resourceGroups/[^/]+/providers/(Microsoft.Compute/virtualMachines|Microsoft.HybridCompute/machines)/[^/]+', row['SourceKey'], re.I):
                raise ValueError('AMA inventory needs a machine ARM ID')
            if kind == 'AWS' and not re.fullmatch(r'\d{12}', row['SourceKey']):
                raise ValueError('AWS inventory needs a 12-digit account ID')
    return rows


def watchlist_op(ws, alias, raw):
    csv_rows(alias, raw)
    return {'id': ws + '/providers/Microsoft.SecurityInsights/watchlists/' + alias, 'api': API, 'body': {'properties': {'displayName': alias, 'provider': 'Customer', 'source': alias + '.csv', 'sourceType': 'Local', 'description': 'Approved customer reference inventory', 'itemsSearchKey': ALIASES[alias][0], 'contentType': 'text/csv', 'numberOfLinesToSkip': 0, 'rawContent': raw}}}


def workbook_op(rg, ws, location, key, notebook):
    book = copy.deepcopy(notebook)
    if book['version'] != 'Notebook/1.0':
        raise ValueError('Unsupported workbook format')
    book['fallbackResourceIds'] = [ws]
    queries = []
    for item in book['items']:
        if item['type'] == 3:
            content = item['content']
            if content['queryType'] != 0 or content['resourceType'].lower() != 'microsoft.operationalinsights/workspaces':
                raise ValueError('Unexpected query source')
            content['crossComponentResources'] = [ws]
            for alias in ALIASES:
                content['query'] = content['query'].replace("_GetWatchlist('lab-" + alias + "')", "_GetWatchlist('" + alias + "')")
            queries.append(content['query'])
        elif item['type'] != 1:
            raise ValueError('Unexpected workbook item')
    rid = str(uuid.uuid5(uuid.NAMESPACE_URL, ws.lower() + '/monitoring-v1/' + key))
    return {'id': rg + '/providers/Microsoft.Insights/workbooks/' + rid, 'api': '2021-08-01', 'body': {'location': location, 'kind': 'shared', 'properties': {'displayName': 'Sentinel | ' + key, 'serializedData': json.dumps(book), 'version': 'Notebook/1.0', 'sourceId': ws, 'category': 'sentinel'}}}, queries


def health_op(ws, key, template):
    matches = [r for r in template['resources'] if r['name'].endswith(",'" + key + "'))]")]
    if len(matches) != 1 or matches[0]['kind'] != 'Scheduled':
        raise ValueError('Expected one scheduled health rule')
    props = copy.deepcopy(matches[0]['properties'])
    props['enabled'] = False
    rid = str(uuid.uuid5(uuid.NAMESPACE_URL, ws.lower() + '/monitoring-v1/' + key))
    return {'id': ws + '/providers/Microsoft.SecurityInsights/alertRules/' + rid, 'api': API, 'body': {'kind': 'Scheduled', 'properties': props}}


def cost_summary(rows, rate, currency):
    if (rate is not None and (type(rate) not in (int, float) or not math.isfinite(rate) or rate < 0)) or not re.fullmatch(r'[A-Z]{3}', currency):
        raise ValueError('Invalid illustrative rate or currency')
    values = [row['GB'] for row in rows]
    if any(type(v) not in (int, float) or not math.isfinite(v) or v < 0 for v in values):
        raise ValueError('Invalid usage quantity')
    total = math.fsum(values)
    return {'observed_billable_gb': round(total, 6), 'illustrative_ingestion_cost': round(total * rate, 2) if rows and rate is not None else None, 'currency': currency, 'rate_per_gb': rate, 'usage_rows': len(rows), 'is_invoice': False}


def validate_config(cfg):
    if set(cfg) != {'workbooks', 'watchlists', 'health_rules', 'approved_tables', 'cost_rate_per_gb', 'currency'} or not isinstance(cfg['watchlists'], dict):
        raise ValueError('Unexpected configuration fields')
    for key, allowed in [('workbooks', DASHBOARDS), ('health_rules', HEALTH)]:
        selected = cfg[key]
        if not isinstance(selected, list) or len(set(selected)) != len(selected) or not set(selected) <= set(allowed):
            raise ValueError('Unknown or duplicate selection')
    if not set(cfg['watchlists']) <= set(ALIASES):
        raise ValueError('Unknown watchlist alias')
    allowed = set(' '.join(v[0] for v in DASHBOARDS.values()).split()) | {v[0] for v in HEALTH.values()}
    tables = cfg['approved_tables']
    if not isinstance(tables, list) or len(set(tables)) != len(tables) or not set(tables) <= allowed:
        raise ValueError('Unknown or duplicate approved table')
    cost_summary([], cfg['cost_rate_per_gb'], cfg['currency'])


def requirements(cfg, key, aliases, health=False):
    tables, needed = (HEALTH if health else DASHBOARDS)[key]
    if not set(tables.split()) <= set(cfg['approved_tables']):
        raise ValueError('Unapproved required table: ' + key)
    if health and needed and 'health-expected-sources' not in aliases:
        raise ValueError('Health inventory missing')
    if not health and not set(needed.split()) <= aliases:
        raise ValueError('Required workbook watchlist missing')


def az(*args):
    return json.loads(subprocess.check_output(['az', *args, '-o', 'json'], text=True))


def listing(url, sub):
    result = az('rest', '--method', 'get', '--url', url, '--subscription', sub)
    if result.get('nextLink') or not isinstance(result.get('value'), list):
        raise ValueError('Incomplete inventory; review separately')
    return result['value']


def query(guid, sub, kql, duration):
    return az('monitor', 'log-analytics', 'query', '--workspace', guid, '--subscription', sub, '--analytics-query', kql, '--timespan', duration)


def build(c, cfg, stage, private_dir):
    validate_config(cfg)
    tenant, sub, rg, ws = scope(c)
    account = az('account', 'show')
    if (account['tenantId'].lower(), account['id'].lower(), account['environmentName']) != (tenant, sub, 'AzureCloud'):
        raise ValueError('Wrong cloud, tenant or subscription')
    workspace = az('resource', 'show', '--ids', ws, '--subscription', sub)
    guid = str(uuid.UUID(workspace['properties']['customerId']))
    base = ARM + ws + '/providers/Microsoft.SecurityInsights'
    az('rest', '--method', 'get', '--url', base + '/onboardingStates/default?api-version=2024-03-01', '--subscription', sub)
    if workspace['id'].lower() != ws.lower():
        raise ValueError('Workspace identity mismatch')
    if stage == 'report':
        if 'Usage' not in cfg['approved_tables']:
            raise ValueError('Usage table not approved')
        rows = query(guid, sub, USAGE, 'P8D')
        return {'workspace': ws, 'usage': rows, 'estimate': cost_summary(rows, cfg['cost_rate_per_gb'], cfg['currency'])}
    watchlists = listing(base + '/watchlists?api-version=' + API, sub)
    aliases = {i['name'].lower() for i in watchlists}
    ops = []
    if stage == 'watchlists':
        for alias, filename in cfg['watchlists'].items():
            if alias in aliases:
                raise ValueError('Existing watchlist alias; no overwrite')
            path = (private_dir / filename).resolve()
            if private_dir not in path.parents or Path(__file__).resolve().parents[3] in path.parents:
                raise ValueError('CSV must be under the private config directory, outside Git')
            ops.append(watchlist_op(ws, alias, path.read_text(encoding='utf-8-sig')))
        existing = watchlists
    elif stage == 'workbooks':
        previous = Path(__file__).resolve().parents[2] / '12-workbooks-watchlists/workbooks'
        for key in cfg['workbooks']:
            requirements(cfg, key, aliases)
            if key == 'cost-usage':
                notebook = {'version': 'Notebook/1.0', 'items': [{'type': 1, 'name': 'intro', 'content': {'json': '# Billable ingestion\nVolume estimate, not an invoice. Compare with Cost Management.'}}, {'type': 3, 'name': 'usage', 'content': {'version': 'KqlItem/1.0', 'title': 'Completed UTC days by table', 'query': USAGE, 'queryType': 0, 'resourceType': 'microsoft.operationalinsights/workspaces', 'size': 1, 'timeContext': {'durationMs': 691200000}, 'visualization': 'table'}}]}
            else:
                notebook = json.loads((previous / (key + '.json')).read_text())
            op, queries = workbook_op(rg, ws, workspace['location'], key, notebook)
            for kql in queries:
                query(guid, sub, kql + '\n| take 1', 'P90D')
            ops.append(op)
        existing = az('resource', 'list', '--resource-group', rg.split('/')[-1], '--subscription', sub, '--resource-type', 'Microsoft.Insights/workbooks')
    else:
        previous = Path(__file__).resolve().parents[2] / '13-log-ingestion-health-monitoring/templates/analytics-rules.json'
        template = json.loads(previous.read_text())
        existing = listing(base + '/alertRules?api-version=' + API, sub)
        for key in cfg['health_rules']:
            requirements(cfg, key, aliases, health=True)
            kind = HEALTH[key][1]
            if kind:
                rows = query(guid, sub, "_GetWatchlist('health-expected-sources') | where SourceType =~ '" + kind + "' and Enabled =~ 'true' | summarize Records=count()", 'P14D')
                if not rows or rows[0]['Records'] < 1:
                    raise ValueError('No enabled expected sources: ' + kind)
            op = health_op(ws, key, template)
            props = op['body']['properties']
            query(guid, sub, props['query'] + '\n| take 1', props['queryPeriod'])
            if any(i['properties'].get('displayName') == props['displayName'] or i['properties'].get('query') == props['query'] for i in existing):
                raise ValueError('Existing matching health rule; review manually')
            ops.append(op)
    occupied = {i['id'].lower() for i in existing}
    if any(op['id'].lower() in occupied for op in ops):
        raise ValueError('Existing resource collision; no overwrite')
    return {'stage': stage, 'tenant': tenant, 'subscription': sub, 'workspace': ws, 'operations': ops}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('prepared', type=Path)
    p.add_argument('config', type=Path)
    p.add_argument('stage', choices=['watchlists', 'workbooks', 'health', 'report'])
    p.add_argument('--apply-digest')
    p.add_argument('--change-reference')
    p.add_argument('--plan-output', type=Path)
    a = p.parse_args()
    if a.stage == 'report' and a.apply_digest:
        p.error('report is read-only')
    plan = build(json.loads((a.prepared / 'customer.tfvars.json').read_text()), json.loads(a.config.read_text()), a.stage, a.config.resolve().parent)
    if a.stage == 'report':
        print(json.dumps(plan, indent=2))
        return
    fingerprint = digest(plan)
    if a.plan_output:
        dest = a.plan_output.resolve()
        if Path(__file__).resolve().parents[3] in dest.parents or a.apply_digest:
            raise ValueError('Plan output is private and plan-only')
        with os.fdopen(os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'w') as handle:
            json.dump(plan, handle, indent=2)
    if a.apply_digest:
        if a.apply_digest != fingerprint or not a.change_reference:
            raise ValueError('Changed plan or missing approval reference')
        for op in plan['operations']:
            with tempfile.TemporaryDirectory() as directory:
                body = Path(directory) / 'body.json'
                body.write_text(json.dumps(op['body']))
                subprocess.run(['az', 'rest', '--method', 'put', '--url', ARM + op['id'] + '?api-version=' + op['api'], '--subscription', plan['subscription'], '--body', '@' + str(body), '-o', 'none'], check=True)
        print('Submitted approved resources; verify provisioning and actual monitoring.')
    else:
        print(json.dumps({'stage': a.stage, 'workspace': plan['workspace'], 'operations': [{'id': op['id'], 'body_sha256': digest(op['body'])} for op in plan['operations']]}, indent=2))
        print('Review private CSVs, selected source templates and SHA-256:', fingerprint)


if __name__ == '__main__':
    main()
