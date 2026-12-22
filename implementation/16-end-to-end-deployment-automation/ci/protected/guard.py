"""Local policy checks and exact-plan artifact binding for protected CI."""
import hashlib
import json
import os
import re
import zipfile
from pathlib import Path

MAX_BYTES = 100_000_000
FILES = ('approved.tfplan', 'review.txt', 'manifest.json')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def context(env):
    if env.get('REPO_PRIVATE') != 'true' or env.get('GITHUB_REF') != 'refs/heads/main' or env.get('GITHUB_RUN_ATTEMPT') != '1':
        raise ValueError('Private main-branch first-attempt run required')
    target = env['TARGET']
    if target not in ('dev', 'prod') or not re.fullmatch(r'[0-9a-f]{40}', env['GITHUB_SHA']) or not env['GITHUB_RUN_ID'].isdigit():
        raise ValueError('Invalid target or run context')
    return dict(target=target, repository=env['GITHUB_REPOSITORY'], commit=env['GITHUB_SHA'], run=env['GITHUB_RUN_ID'])


def validate_scope(c, env, account):
    ctx = context(env)
    if c['environment'] != ctx['target'] or c['tenant_id'].lower() != env['ARM_TENANT_ID'].lower() or c['subscription_id'].lower() != env['ARM_SUBSCRIPTION_ID'].lower():
        raise ValueError('Configuration does not match protected environment')
    if account['tenantId'].lower() != env['ARM_TENANT_ID'].lower() or account['id'].lower() != env['ARM_SUBSCRIPTION_ID'].lower() or account['environmentName'] != 'AzureCloud':
        raise ValueError('Azure account mismatch')
    if c['backend']['container_name'] != 'tfstate-' + ctx['target']:
        raise ValueError('Separate dev/prod state containers required')
    if c['components']['analytics_enable'] is not False:
        raise ValueError('Rule activation excluded from CI')
    return ctx


def inspect(plan):
    if not isinstance(plan.get('resource_changes'), list):
        raise ValueError('Missing plan changes')
    counts = {'create': 0, 'update': 0, 'no-op': 0, 'read': 0}
    for resource in plan['resource_changes']:
        actions = resource['change']['actions']
        if len(actions) != 1 or actions[0] not in counts:
            raise ValueError('Destructive or unexpected action')
        counts[actions[0]] += 1
    return counts


def binding(env, directory, lock):
    return dict(context(env), inputs={name: sha((directory / name).read_bytes()) for name in ('customer.tfvars.json', 'backend.hcl')}, lock=sha(lock.read_bytes()), reference_sha256=sha(env['CHANGE_REFERENCE'].encode()))


def pack(directory, metadata, output):
    plan, review = [(directory / name).read_bytes() for name in FILES[:2]]
    if not plan or not review or len(plan) + len(review) > MAX_BYTES:
        raise ValueError('Empty or oversized plan')
    m = dict(metadata, plan_sha256=sha(plan), review_sha256=sha(review))
    with zipfile.ZipFile(output, 'x', compression=zipfile.ZIP_STORED) as archive:
        archive.writestr(FILES[0], plan)
        archive.writestr(FILES[1], review)
        archive.writestr(FILES[2], json.dumps(m, sort_keys=True))
    return m['plan_sha256']


def unpack(bundle, directory, metadata, expected_plan):
    with zipfile.ZipFile(bundle) as archive:
        if sorted(archive.namelist()) != sorted(FILES) or sum(i.file_size for i in archive.infolist()) > MAX_BYTES + 10000:
            raise ValueError('Unexpected artifact members or size')
        plan, review, raw = [archive.read(name) for name in FILES]
    m = json.loads(raw)
    if m != dict(metadata, plan_sha256=sha(plan), review_sha256=sha(review)) or sha(plan) != expected_plan:
        raise ValueError('Artifact binding or plan hash mismatch')
    with (directory / FILES[0]).open('xb') as handle:
        handle.write(plan)


if __name__ == '__main__':
    import argparse
    import sys
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=['inspect', 'pack', 'unpack'])
    p.add_argument('--directory', type=Path)
    p.add_argument('--lock', type=Path)
    p.add_argument('--bundle', type=Path)
    p.add_argument('--expected-plan')
    a = p.parse_args()
    if a.action == 'inspect':
        print(json.dumps(inspect(json.load(sys.stdin)), sort_keys=True))
    elif a.action == 'pack':
        print(pack(a.directory, binding(os.environ, a.directory, a.lock), a.bundle))
    else:
        unpack(a.bundle, a.directory, binding(os.environ, a.directory, a.lock), a.expected_plan)
