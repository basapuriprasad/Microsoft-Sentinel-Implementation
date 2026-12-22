"""Render reviewed customer settings; no cloud calls or deployments."""
import argparse
import json
import re
import uuid
from pathlib import Path

MANUAL = {'entra_id', 'defender_xdr', 'windows_ama', 'linux_ama', 'palo_alto_cef',
          'aws_cloudtrail', 'custom_api', 'workbooks', 'watchlists', 'soar'}


def exact(obj, keys):
    if not isinstance(obj, dict) or set(obj) != set(keys.split()):
        raise ValueError('Missing or unexpected configuration fields')


def uid(value):
    if not isinstance(value, str) or not re.fullmatch(r'[0-9a-fA-F-]{36}', value):
        raise ValueError('Expected UUID')
    parsed = uuid.UUID(value)
    if not parsed.int or str(parsed) != value.lower():
        raise ValueError('Replace placeholder or invalid UUID')
    return str(parsed)


def render(c):
    exact(c, 'tenant_id subscription_id environment name_prefix location retention_days backend components linux_machine_ids reader_group_ids handoffs')
    tenant, sub = uid(c['tenant_id']), uid(c['subscription_id'])
    env = c['environment']
    if env not in ('dev', 'prod') or not re.fullmatch(r'[a-z][a-z0-9-]{2,19}', c['name_prefix']):
        raise ValueError('Choose dev/prod and a short unique lowercase prefix')
    if not re.fullmatch(r'[a-z][a-z0-9]{1,30}', c['location']):
        raise ValueError('Invalid region syntax')
    if type(c['retention_days']) is not int or not 30 <= c['retention_days'] <= 730:
        raise ValueError('Retention must be 30–730 days')
    b = c['backend']
    exact(b, 'storage_account_name container_name key')
    if not re.fullmatch(r'[a-z0-9]{3,24}', b['storage_account_name']) or b['storage_account_name'].startswith('replace'):
        raise ValueError('Use an approved existing state account')
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{1,61}[a-z0-9]', b['container_name']) or '--' in b['container_name']:
        raise ValueError('Invalid state container')
    if b['key'] != f"sentinel/{c['name_prefix']}/{env}.tfstate":
        raise ValueError('State key must be isolated by prefix and environment')
    f = c['components']
    exact(f, 'activity_export linux_collection analytics_create analytics_enable')
    if any(type(v) is not bool for v in f.values()):
        raise ValueError('Component flags must be booleans')
    if f['analytics_enable'] and not f['analytics_create'] or f['analytics_create'] and not f['activity_export']:
        raise ValueError('Stage Activity ingestion before creating/enabling rules')
    machines = c['linux_machine_ids']
    if not isinstance(machines, dict) or (machines and not f['linux_collection']):
        raise ValueError('Machine associations require Linux collection')
    pattern = rf'/subscriptions/{sub}/resourceGroups/[^/]+/providers/(Microsoft.Compute/virtualMachines|Microsoft.HybridCompute/machines)/[^/]+'
    if any(not re.fullmatch(r'[a-z][a-z0-9-]{0,30}', k) or not re.fullmatch(pattern, v, re.I) for k, v in machines.items()):
        raise ValueError('Use approved same-subscription VM/Arc IDs and stable aliases')
    if len({v.lower() for v in machines.values()}) != len(machines):
        raise ValueError('Duplicate machines')
    if not isinstance(c['reader_group_ids'], list):
        raise ValueError('Reader groups must be a list')
    groups = [uid(v) for v in c['reader_group_ids']]
    if len(groups) != len(set(groups)):
        raise ValueError('Duplicate reader groups')
    handoffs = c['handoffs']
    if not isinstance(handoffs, list) or len(handoffs) != len(set(handoffs)) or not set(handoffs) <= MANUAL:
        raise ValueError('Unknown or duplicate handoff')
    variables = dict(tenant_id=tenant, subscription_id=sub, environment=env,
                     name_prefix=c['name_prefix'], location=c['location'], retention_days=c['retention_days'],
                     linux_machine_ids=machines, reader_group_ids=groups, **f)
    return variables, dict(b, use_azuread_auth=True), {'pending_handoffs': sorted(handoffs), 'verified': False}


def reject_destructive(plan):
    if not isinstance(plan.get('resource_changes'), list):
        raise ValueError('Missing resource changes list')
    for change in plan['resource_changes']:
        actions = change['change']['actions']
        if not actions or any(a not in ('no-op', 'read', 'create', 'update') for a in actions):
            raise ValueError('Unexpected/destructive action: ' + change['address'])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('config', type=Path)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    variables, backend, handoffs = render(json.loads(args.config.read_text()))
    out = args.output.resolve()
    repo = Path(__file__).resolve().parents[2]
    if out == repo or repo in out.parents:
        raise ValueError('Write customer files outside the repository')
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    for name, data in [('customer.tfvars.json', variables), ('handoffs.json', handoffs)]:
        (out / name).write_text(json.dumps(data, indent=2) + '\n')
    (out / 'backend.hcl').write_text(''.join(f'{k} = {json.dumps(v)}\n' for k, v in backend.items()))
    print('Prepared inputs only; review scope, permissions and handoffs before deployment.')


if __name__ == '__main__':
    main()
