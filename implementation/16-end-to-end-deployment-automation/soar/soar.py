"""Review pinned SOAR workers and create disabled incident automation rules."""
import argparse
import hashlib
import json
import re
import subprocess
import tempfile
import uuid
from pathlib import Path

API = '2025-09-01'
ARM = 'https://management.azure.com'
PIN = '653dd61ac487e6a2a8919418d493e10f0340a528'
WORKERS = {
    'notifications': ('06-teams-email-notifications', '71f01f3c495006bdc6f4089b1e2d4abee380f1ab'),
    'enrichment': ('07-automated-incident-enrichment', '2e307b7702bd59b428b20e6413b36d75423a45ff'),
}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def exact(value, fields):
    if not isinstance(value, dict) or set(value) != set(fields.split()):
        raise ValueError('Unexpected or missing fields')


def uid(value):
    result = uuid.UUID(value)
    if not result.int:
        raise ValueError('Placeholder UUID')
    return str(result)


def name(value):
    if not isinstance(value, str) or not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9-]{0,62}', value):
        raise ValueError('Invalid resource name')
    return value


def scope(c, cfg):
    exact(cfg, 'playbook_resource_group workers rules')
    tenant, sub = uid(c['tenant_id']), uid(c['subscription_id'])
    prefix, env = c['name_prefix'], c['environment']
    if not re.fullmatch(r'[a-z][a-z0-9-]{2,19}', prefix) or env not in ('dev', 'prod'):
        raise ValueError('Invalid customer scope')
    suffix = f'{prefix}-{env}-security'
    rg = name(cfg['playbook_resource_group'])
    if rg.lower() == f'rg-{suffix}'.lower():
        raise ValueError('Use a separate dedicated playbook resource group')
    return tenant, sub, f'/subscriptions/{sub}/resourceGroups/rg-{suffix}/providers/Microsoft.OperationalInsights/workspaces/law-{suffix}', f'/subscriptions/{sub}/resourceGroups/{rg}'


def worker_parameters(item, location, workspace_guid):
    exact(item, 'kind name settings')
    kind, settings = item['kind'], item['settings']
    if kind not in WORKERS:
        raise ValueError('Unsupported worker; containment is not automated')
    params = dict(playbookName=name(item['name']), location=location, dryRun=True)
    if kind == 'notifications':
        exact(settings, 'teamsConnectionName office365ConnectionName teamId channelId socEmail workspaceLabel')
        for key in ('teamsConnectionName', 'office365ConnectionName'):
            name(settings[key])
        uid(settings['teamId'])
        if not re.fullmatch(r'19:[A-Za-z0-9_@.\-]+', settings['channelId']) or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', settings['socEmail']):
            raise ValueError('Invalid internal destination syntax')
        if not isinstance(settings['workspaceLabel'], str) or not 1 <= len(settings['workspaceLabel']) <= 80:
            raise ValueError('Invalid workspace label')
        params.update(settings)
    else:
        exact(settings, '')
        params.update(workspaceId=uid(workspace_guid), allowedUserIds=[], allowedDeviceIds=[])
    return params


def pinned_template(root, kind):
    folder, expected = WORKERS[kind]
    path = root / 'playbooks' / folder / 'azuredeploy.json'
    raw = path.read_bytes()
    blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
    if blob != expected:
        raise ValueError('Template bytes differ from reviewed repository revision')
    template = json.loads(raw)
    resources = template['resources']
    if len(resources) != 1 or resources[0]['type'] != 'Microsoft.Logic/workflows' or resources[0]['properties']['state'] != 'Disabled':
        raise ValueError('Expected one disabled Logic App')
    return template


def incident_parent(resource):
    triggers = resource['properties']['definition']['triggers']
    if len(triggers) != 1:
        raise ValueError('Expected one native incident trigger')
    trigger = next(iter(triggers.values()))
    inputs = trigger.get('inputs', {})
    if trigger.get('type') != 'ApiConnectionWebhook' or inputs.get('path') != '/incident-creation':
        raise ValueError('HTTP worker or unsupported trigger cannot be attached')
    if resource.get('identity', {}).get('type') != 'SystemAssigned':
        raise ValueError('Parent requires system-assigned identity in this template')
    uid(resource['identity']['principalId'])
    connection = resource['properties']['parameters']['$connections']['value']['azuresentinel']
    if inputs.get('host', {}).get('connection', {}).get('name') != "@parameters('$connections')['azuresentinel']['connectionId']":
        raise ValueError('Expected the approved Sentinel connector binding')
    if not connection['id'].lower().endswith('/managedapis/azuresentinel') or connection.get('connectionProperties', {}).get('authentication', {}).get('type') != 'ManagedServiceIdentity':
        raise ValueError('Expected managed identity Sentinel connection')
    return digest({'definition': resource['properties']['definition'], 'parameters': resource['properties']['parameters'], 'principalId': resource['identity']['principalId']})


def rule_operation(item, workspace, rg, tenant, existing, parent=None):
    exact(item, 'key order severity analytics_rule_ids parent_name')
    key = name(item['key'])
    order, severity = item['order'], item['severity']
    if type(order) is not int or not 1 <= order <= 1000 or severity not in ('High', 'Medium'):
        raise ValueError('Invalid order or severity')
    ids = item['analytics_rule_ids']
    if not isinstance(ids, list) or not ids:
        raise ValueError('Explicit analytics rule UUIDs required')
    ids = [uid(x) for x in ids]
    if len(set(ids)) != len(ids):
        raise ValueError('Duplicate analytics rule IDs')
    base = workspace + '/providers/Microsoft.SecurityInsights'
    rid = str(uuid.uuid5(uuid.NAMESPACE_URL, 'sentinel-soar-v1/' + key.lower()))
    title = 'SOAR v1: ' + key
    for entry in existing:
        p = entry['properties']
        if entry['name'].lower() == rid or p['displayName'].casefold() == title.casefold() or p['order'] == order:
            raise ValueError('Existing rule ID, name or order collision')
    actions = [{'order': 1, 'actionType': 'AddIncidentTask', 'actionConfiguration': {'title': 'Review incident evidence and response scope', 'description': 'Confirm affected entities, verify ownership and obtain separate approval before containment.'}}]
    parent_hash = None
    if item['parent_name']:
        parent_id = rg + '/providers/Microsoft.Logic/workflows/' + name(item['parent_name'])
        if parent is None or parent['id'].lower() != parent_id.lower():
            raise ValueError('Parent outside approved scope')
        parent_hash = incident_parent(parent)
        actions.append({'order': 2, 'actionType': 'RunPlaybook', 'actionConfiguration': {'logicAppResourceId': parent_id, 'tenantId': tenant}})
    condition = lambda prop, op, values: {'conditionType': 'Property', 'conditionProperties': {'propertyName': prop, 'operator': op, 'propertyValues': values}}
    props = {'displayName': title, 'order': order, 'triggeringLogic': {'isEnabled': False, 'triggersOn': 'Incidents', 'triggersWhen': 'Created', 'conditions': [condition('IncidentSeverity', 'Equals', [severity]), condition('IncidentRelatedAnalyticRuleIds', 'Contains', [base + '/alertRules/' + x for x in ids])]}, 'actions': actions}
    return {'url': ARM + base + '/automationRules/' + rid + '?api-version=' + API, 'body': {'properties': props}, 'parent_definition_sha256': parent_hash}


def az(*args):
    return json.loads(subprocess.check_output(['az', *args, '-o', 'json'], text=True))


def build(c, cfg, stage, source):
    tenant, sub, workspace, rg = scope(c, cfg)
    account = az('account', 'show')
    if (account['tenantId'].lower(), account['id'].lower(), account['environmentName']) != (tenant, sub, 'AzureCloud'):
        raise ValueError('Wrong cloud or account scope')
    w = az('resource', 'show', '--ids', workspace, '--subscription', sub)
    az('rest', '--method', 'get', '--url', ARM + workspace + '/providers/Microsoft.SecurityInsights/onboardingStates/default?api-version=2024-03-01', '--subscription', sub)
    group = az('group', 'show', '--name', rg.split('/')[-1], '--subscription', sub)
    if group['id'].lower() != rg.lower():
        raise ValueError('Wrong playbook resource group')
    ops = []
    if stage == 'workers':
        inventory = az('resource', 'list', '--resource-group', rg.split('/')[-1], '--subscription', sub)
        used = {i['id'].lower() for i in inventory}
        for item in cfg['workers']:
            params = worker_parameters(item, group['location'], w['properties']['customerId'])
            target = (rg + '/providers/Microsoft.Logic/workflows/' + params['playbookName']).lower()
            if target in used:
                raise ValueError('Existing or duplicate workflow; no overwrite')
            used.add(target)
            template = pinned_template(source, item['kind'])
            for param, connector in [('teamsConnectionName', 'teams'), ('office365ConnectionName', 'office365')]:
                if param in params:
                    connection = az('resource', 'show', '--ids', rg + '/providers/Microsoft.Web/connections/' + params[param], '--subscription', sub)
                    if not connection['properties']['api']['id'].lower().endswith('/managedapis/' + connector) or connection['location'].lower() != group['location'].lower():
                        raise ValueError('Wrong API connection type or region')
            ops.append({'template': template, 'parameters': {k: {'value': v} for k, v in params.items()}})
    else:
        base = ARM + workspace + '/providers/Microsoft.SecurityInsights'
        data = az('rest', '--method', 'get', '--url', base + '/automationRules?api-version=' + API, '--subscription', sub)
        if data.get('nextLink'):
            raise ValueError('Incomplete automation rule inventory')
        existing = data['value']
        for item in cfg['rules']:
            for key in item['analytics_rule_ids']:
                az('rest', '--method', 'get', '--url', base + '/alertRules/' + uid(key) + '?api-version=' + API, '--subscription', sub)
            parent = az('resource', 'show', '--ids', rg + '/providers/Microsoft.Logic/workflows/' + name(item['parent_name']), '--subscription', sub) if item['parent_name'] else None
            op = rule_operation(item, workspace, rg, tenant, existing, parent)
            ops.append(op)
            existing.append({'name': op['url'].split('/')[-1].split('?')[0], 'properties': op['body']['properties']})
    return {'stage': stage, 'tenant': tenant, 'subscription': sub, 'workspace': workspace, 'playbook_rg': rg, 'operations': ops}


def arm_worker(op, plan, apply=False):
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory)
        template, params = path / 'template.json', path / 'parameters.json'
        template.write_text(json.dumps(op['template']))
        params.write_text(json.dumps({'$schema': 'https://schema.management.azure.com/schemas/2019-04-01/deploymentParameters.json#', 'contentVersion': '1.0.0.0', 'parameters': op['parameters']}))
        args = ['az', 'deployment', 'group', 'create' if apply else 'what-if', '--subscription', plan['subscription'], '--resource-group', plan['playbook_rg'].split('/')[-1], '--mode', 'Incremental', '--template-file', str(template), '--parameters', '@' + str(params)]
        subprocess.run(args, check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('prepared', type=Path)
    p.add_argument('config', type=Path)
    p.add_argument('stage', choices=['workers', 'rules'])
    p.add_argument('--source', type=Path)
    p.add_argument('--apply-digest')
    p.add_argument('--change-reference')
    a = p.parse_args()
    if a.stage == 'workers' and a.source is None:
        p.error('workers require --source pointing to the reviewed SOAR checkout')
    plan = build(json.loads((a.prepared / 'customer.tfvars.json').read_text()), json.loads(a.config.read_text()), a.stage, a.source)
    if a.apply_digest:
        if a.apply_digest != digest(plan) or not a.change_reference:
            raise ValueError('Changed plan or missing change approval')
        for op in plan['operations']:
            if a.stage == 'workers':
                arm_worker(op, plan, apply=True)
            else:
                az('rest', '--method', 'put', '--url', op['url'], '--subscription', plan['subscription'], '--body', json.dumps(op['body']))
        print('Submitted disabled resources; complete authorization and pilot verification.')
    else:
        if a.stage == 'workers':
            for op in plan['operations']:
                arm_worker(op, plan)
        print(json.dumps(plan, indent=2))
        print('Review plan and what-if, then approve SHA-256:', digest(plan))


if __name__ == '__main__':
    main()
