"""Coordinate reviewed Project 16 stages; no unattended cloud apply."""
import argparse
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from contextlib import contextmanager
import fcntl

ROOT = Path(__file__).resolve().parent.parent
SECTIONS = ('customer', 'native', 'content', 'monitoring', 'soar')
WRITE = {'foundation', 'packages', 'native-connect', 'watchlists', 'native-rules', 'content-rules', 'workbooks', 'health', 'soar-workers', 'soar-rules'}
GATES = {'packages-ready', 'sources-ready', 'watchlists-ready', 'soar-ready', 'handover'}
CHECK = {'foundation-check', 'usage-report'}
DONE = {'submitted', 'check-passed', 'confirmed'}


def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stages(cfg):
    if set(cfg) != set(SECTIONS) or any(not isinstance(cfg[k], dict) for k in SECTIONS):
        raise ValueError('Expected customer, native, content, monitoring and soar objects')
    n, c, m, s = (cfg[k] for k in ('native', 'content', 'monitoring', 'soar'))
    if cfg['customer'].get('components', {}).get('analytics_enable', False) or n.get('enable_on_create', False) or any(t.get('enabled') is not False for t in c['templates']):
        raise ValueError('Create detections disabled; activation requires separate approval')
    seq = ['foundation', 'foundation-check']
    if c['packages']:
        seq += ['packages', 'packages-ready']
    if n['entra'] or n['firewall_ids'] or n['vault_ids'] or n['blob_service_ids'] or n['defender_xdr']:
        seq += ['native-connect']
    seq += ['sources-ready']
    if m['watchlists']:
        seq += ['watchlists', 'watchlists-ready']
    for key, selected in [('native-rules', n['rules']), ('content-rules', c['templates']), ('workbooks', m['workbooks']), ('health', m['health_rules'])]:
        if selected:
            seq.append(key)
    if 'Usage' in m['approved_tables']:
        seq.append('usage-report')
    if s['workers']:
        seq.append('soar-workers')
    if s['workers'] or s['rules']:
        seq.append('soar-ready')
    if s['rules']:
        seq.append('soar-rules')
    return seq + ['handover']


def private(path):
    path = path.resolve()
    repo = ROOT.parents[1]
    if path == repo or repo in path.parents:
        raise ValueError('Use private paths outside the repository')
    return path


def save(path, value):
    tmp = path.with_name(path.name + '.tmp')
    with tmp.open('w', encoding='utf-8') as f:
        json.dump(value, f, indent=2)
        f.write('\n')
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def revision():
    subprocess.run(['git', '-C', str(ROOT), 'diff', 'HEAD', '--quiet', '--'], check=True)
    return subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip()


def manifest(run):
    paths = [*run.glob('*.json'), *run.glob('csv/*.csv'), run / 'prepared/customer.tfvars.json', run / 'prepared/backend.hcl', run / 'prepared/handoffs.json']
    return {str(p.relative_to(run)): sha(p) for p in sorted(paths) if p.name not in ('state.json', 'manifest.json')}


def initialize(config, run):
    config, run = private(config), private(run)
    cfg = json.loads(config.read_text(encoding='utf-8'))
    seq = stages(cfg)
    rev = revision()
    run.mkdir(mode=0o700, parents=True, exist_ok=False)
    (run / 'logs').mkdir(mode=0o700)
    (run / 'csv').mkdir(mode=0o700)
    for alias, filename in cfg['monitoring']['watchlists'].items():
        if not re.fullmatch(r'[a-z][a-z0-9-]{0,62}', alias):
            raise ValueError('Invalid CSV alias')
        src = private(config.parent / filename)
        if config.parent not in src.parents or src.suffix.lower() != '.csv':
            raise ValueError('CSV must be in the private configuration directory')
        dest = run / 'csv' / (alias + '.csv')
        shutil.copyfile(src, dest)
        cfg['monitoring']['watchlists'][alias] = str(dest.relative_to(run))
    for section in SECTIONS:
        save(run / (section + '.json'), cfg[section])
    subprocess.run([sys.executable, str(ROOT / 'prepare.py'), str(run / 'customer.json'), str(run / 'prepared')], check=True)
    save(run / 'manifest.json', manifest(run))
    save(run / 'state.json', {'revision': rev, 'created': now(), 'stages': {s: {'status': 'pending'} for s in seq}, 'events': []})


@contextmanager
def locked(run):
    with (run / '.lock').open('a') as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def load(run, verify=True):
    state = json.loads((run / 'state.json').read_text())
    if verify and (revision() != state['revision'] or manifest(run) != json.loads((run / 'manifest.json').read_text())):
        raise ValueError('Reviewed code revision or immutable inputs changed; reconcile before proceeding')
    return state


def require_next(state, stage):
    if stage not in state['stages']:
        raise ValueError('Stage not selected')
    for key, record in state['stages'].items():
        if key == stage:
            return record
        if record['status'] not in DONE:
            raise ValueError('Unfinished dependency: ' + key)
    raise ValueError('Unknown stage')


def command(run, stage, action, fingerprint=None, reference=None, source=None):
    prepared = str(run / 'prepared')
    if stage == 'foundation':
        return ['bash', str(ROOT / 'deploy.sh'), action, prepared] + ([fingerprint] if action == 'apply' else [])
    if stage == 'foundation-check':
        return ['bash', str(ROOT / 'verify.sh'), prepared]
    mapping = {'packages': ('content-hub', 'content', 'packages'), 'native-connect': ('native', 'native', 'connect'), 'native-rules': ('native', 'native', 'rules'), 'content-rules': ('content-hub', 'content', 'rules'), 'watchlists': ('monitoring', 'monitoring', 'watchlists'), 'workbooks': ('monitoring', 'monitoring', 'workbooks'), 'health': ('monitoring', 'monitoring', 'health'), 'usage-report': ('monitoring', 'monitoring', 'report'), 'soar-workers': ('soar', 'soar', 'workers'), 'soar-rules': ('soar', 'soar', 'rules')}
    folder, module, mode = mapping[stage]
    cmd = [sys.executable, str(ROOT / folder / (module + '.py')), prepared, str(run / (module + '.json')), mode]
    if stage == 'soar-workers':
        if source is None:
            raise ValueError('Supply --soar-source for the reviewed SOAR checkout')
        cmd += ['--source', str(private(source))]
    if action == 'apply':
        cmd += ['--apply-digest', fingerprint, '--change-reference', reference]
    if action == 'plan' and folder == 'monitoring':
        cmd += ['--plan-output', str(run / 'logs' / (stage + '-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f') + '.json'))]
    return cmd


def plan_hash(stage, output, run):
    if stage == 'foundation':
        expected = sha(run / 'prepared/approved.tfplan')
        matches = re.findall(r'^([a-f0-9]{64})\s+[^\r\n]*approved\.tfplan\s*$', output, re.M)
        if matches != [expected]:
            raise ValueError('Foundation plan hash missing or mismatched')
        return expected
    matches = re.findall(r'^Review[^\r\n]*SHA-256:\s*([a-f0-9]{64})\s*$', output, re.M)
    if len(matches) != 1:
        raise ValueError('Expected exactly one reviewed stage digest')
    return matches[0]


def record(run, state, stage, status, **details):
    state['stages'][stage] = dict(status=status, at=now(), **details)
    state['events'].append({'stage': stage, **state['stages'][stage]})
    save(run / 'state.json', state)


def execute(run, state, stage, action, fingerprint=None, reference=None, source=None):
    rec = require_next(state, stage)
    status = rec['status']
    if action == 'confirm':
        if stage not in GATES or status != 'pending' or not reference or not reference.strip():
            raise ValueError('Pending manual gate and evidence reference required')
        record(run, state, stage, 'confirmed', evidence=reference)
        return
    if action == 'plan' and (stage not in WRITE or status not in ('pending', 'plan-failed', 'planned')):
        raise ValueError('Stage cannot be planned')
    if action == 'apply' and (stage not in WRITE or status != 'planned' or fingerprint != rec.get('digest') or not reference or not reference.strip()):
        raise ValueError('Apply requires the exact recorded plan digest and approval reference')
    if action == 'check' and (stage not in CHECK or status not in ('pending', 'check-failed')):
        raise ValueError('Stage cannot be checked')
    cmd = command(run, stage, action, fingerprint, reference, source)
    log = 'logs/' + stage + '-' + action + '-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f') + '.log'
    record(run, state, stage, action + '-running', log=log)
    env = os.environ.copy()
    if action == 'apply':
        env['CHANGE_APPROVAL_REFERENCE'] = reference
    try:
        with (run / log).open('x', encoding='utf-8') as handle:
            result = subprocess.run(cmd, env=env, stdout=handle, stderr=subprocess.STDOUT)
        if result.returncode:
            raise RuntimeError('Stage command failed; inspect private log')
        if action == 'plan':
            value = plan_hash(stage, (run / log).read_text(errors='replace'), run)
            record(run, state, stage, 'planned', digest=value, log=log)
        elif action == 'apply':
            record(run, state, stage, 'submitted', digest=fingerprint, approval=reference, log=log)
        else:
            record(run, state, stage, 'check-passed', log=log)
    except BaseException:
        record(run, state, stage, action + '-failed', log=log)
        raise


def report(state):
    esc = lambda v: html.escape(str(v), quote=True)
    rows = []
    for stage, rec in state['stages'].items():
        rows.append('<tr>' + ''.join('<td>' + esc(x) + '</td>' for x in (stage, rec['status'], rec.get('at', ''), rec.get('evidence', rec.get('approval', '')), rec.get('log', ''))) + '</tr>')
    finished = sum(r['status'] in DONE for r in state['stages'].values())
    total = len(rows)
    return '<!doctype html><html lang="en"><meta charset="utf-8"><title>Sentinel deployment handover</title><style>body{font:16px system-ui;margin:3rem;max-width:1100px}table{border-collapse:collapse;width:100%}td,th{border:1px solid #ccc;padding:.6rem;text-align:left}th{background:#eee}td{overflow-wrap:anywhere}</style><h1>Sentinel deployment handover</h1><p>Completed workflow gates: ' + str(finished) + '/' + str(total) + '. Submitted means the deployment command succeeded, not operational acceptance. Check-passed means the command exited successfully; review actual results. Confirmed is an operator attestation, not independent verification.</p><p>Code revision: ' + esc(state['revision']) + '</p><table><thead><tr><th>Stage</th><th>Status</th><th>UTC timestamp</th><th>Reference</th><th>Private log</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table><h2>Acceptance boundary</h2><p>Confirm source coverage, actual resource provisioning, licenses, permissions, rule tuning, incident response, cost reconciliation, notification and independent monitoring. No automatic production sign-off or activation is represented.</p></html>\n'


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=['preview', 'init', 'status', 'plan', 'apply', 'check', 'confirm', 'report'])
    p.add_argument('run', type=Path)
    p.add_argument('--config', type=Path)
    p.add_argument('--stage')
    p.add_argument('--digest')
    p.add_argument('--reference')
    p.add_argument('--soar-source', type=Path)
    a = p.parse_args()
    run = private(a.run)
    if a.action == 'preview':
        if a.config is None:
            p.error('preview requires --config')
        for stage in stages(json.loads(a.config.read_text(encoding='utf-8'))):
            print(stage)
        return
    if a.action == 'init':
        if a.config is None:
            p.error('init requires --config')
        initialize(a.config, run)
        return
    with locked(run):
        state = load(run, verify=a.action not in ('status', 'report'))
        if a.action == 'status':
            for key, rec in state['stages'].items():
                print(key, rec['status'])
        elif a.action == 'report':
            (run / 'handover.html').write_text(report(state), encoding='utf-8')
            print('Private handover.html generated')
        else:
            execute(run, state, a.stage, a.action, a.digest, a.reference, a.soar_source)
            print(a.stage, state['stages'][a.stage]['status'])
            if a.action == 'plan':
                print('Review private log and plan; digest:', state['stages'][a.stage]['digest'])


if __name__ == '__main__':
    main()
