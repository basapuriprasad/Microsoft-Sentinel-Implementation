import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace

import orchestrate as o


BASE = {
    'customer': {},
    'native': {'entra': False, 'firewall_ids': [], 'vault_ids': [], 'blob_service_ids': [], 'defender_xdr': False, 'rules': []},
    'content': {'packages': [], 'templates': []},
    'monitoring': {'watchlists': {}, 'workbooks': [], 'health_rules': [], 'approved_tables': []},
    'soar': {'workers': [], 'rules': []},
}


class Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.run = Path(self.temp.name)
        (self.run / 'logs').mkdir()
        (self.run / 'prepared').mkdir()
        self.state = {'revision': 'abc', 'stages': {'foundation': {'status': 'pending'}, 'foundation-check': {'status': 'pending'}, 'sources-ready': {'status': 'pending'}, 'handover': {'status': 'pending'}}, 'events': []}

    def test_minimal_order(self):
        self.assertEqual(o.stages(BASE), ['foundation', 'foundation-check', 'sources-ready', 'handover'])

    def test_full_order(self):
        cfg = copy.deepcopy(BASE)
        cfg['content'].update(packages=[{}], templates=[{'enabled': False}])
        cfg['native'].update(entra=True, rules=['x'])
        cfg['monitoring'].update(watchlists={'a': 'a.csv'}, workbooks=['x'], health_rules=['x'], approved_tables=['Usage'])
        cfg['soar'].update(workers=[{}], rules=[{}])
        seq = o.stages(cfg)
        self.assertLess(seq.index('packages-ready'), seq.index('native-connect'))
        self.assertLess(seq.index('sources-ready'), seq.index('native-rules'))
        self.assertLess(seq.index('watchlists-ready'), seq.index('content-rules'))
        self.assertLess(seq.index('soar-ready'), seq.index('soar-rules'))
        self.assertEqual(seq[-1], 'handover')

    def test_enabled_rule_rejected(self):
        cfg = copy.deepcopy(BASE)
        cfg['content']['templates'] = [{'enabled': True}]
        with self.assertRaises(ValueError): o.stages(cfg)

    def test_missing_section(self):
        with self.assertRaises(ValueError): o.stages({'customer': {}})

    def test_dependency_block(self):
        with self.assertRaises(ValueError): o.require_next(self.state, 'sources-ready')

    def test_unknown_stage(self):
        with self.assertRaises(ValueError): o.require_next(self.state, 'unknown')

    def test_wrong_approval(self):
        self.state['stages']['foundation'] = {'status': 'planned', 'digest': 'a'*64}
        with self.assertRaises(ValueError): o.execute(self.run, self.state, 'foundation', 'apply', 'b'*64, 'change')

    def test_missing_approval(self):
        self.state['stages']['foundation'] = {'status': 'planned', 'digest': 'a'*64}
        with self.assertRaises(ValueError): o.execute(self.run, self.state, 'foundation', 'apply', 'a'*64)

    def test_foundation_hash(self):
        path = self.run / 'prepared/approved.tfplan'
        path.write_bytes(b'plan')
        expected = o.sha(path)
        self.assertEqual(o.plan_hash('foundation', expected + '  ' + str(path), self.run), expected)
        with self.assertRaises(ValueError): o.plan_hash('foundation', 'a'*64 + '  ' + str(path), self.run)

    def test_native_hash(self):
        output = 'Review and approve SHA-256: ' + 'b'*64 + '\n'
        self.assertEqual(o.plan_hash('native-connect', output, self.run), 'b'*64)
        with self.assertRaises(ValueError): o.plan_hash('native-connect', output*2, self.run)

    def test_apply_arguments(self):
        cmd = o.command(self.run, 'native-rules', 'apply', 'a'*64, 'CHG-1')
        self.assertEqual(cmd[-4:], ['--apply-digest', 'a'*64, '--change-reference', 'CHG-1'])
        self.assertIn('rules', cmd)

    def test_soar_source_required(self):
        with self.assertRaises(ValueError): o.command(self.run, 'soar-workers', 'plan')

    def test_manual_gate(self):
        self.state['stages']['foundation']['status'] = 'submitted'
        self.state['stages']['foundation-check']['status'] = 'check-passed'
        with self.assertRaises(ValueError): o.execute(self.run, self.state, 'sources-ready', 'confirm')
        o.execute(self.run, self.state, 'sources-ready', 'confirm', reference='EVIDENCE-1')
        self.assertEqual(self.state['stages']['sources-ready']['status'], 'confirmed')

    @patch('orchestrate.subprocess.run')
    def test_apply_success_not_acceptance(self, mock):
        mock.return_value = SimpleNamespace(returncode=0)
        self.state['stages']['foundation'] = {'status': 'planned', 'digest': 'a'*64}
        o.execute(self.run, self.state, 'foundation', 'apply', 'a'*64, 'CHG-1')
        self.assertEqual(self.state['stages']['foundation']['status'], 'submitted')
        self.assertEqual(mock.call_args.kwargs['env']['CHANGE_APPROVAL_REFERENCE'], 'CHG-1')
        self.assertEqual(self.state['stages']['handover']['status'], 'pending')

    @patch('orchestrate.subprocess.run')
    def test_apply_failure_blocks_retry(self, mock):
        mock.return_value = SimpleNamespace(returncode=1)
        self.state['stages']['foundation'] = {'status': 'planned', 'digest': 'a'*64}
        with self.assertRaises(RuntimeError): o.execute(self.run, self.state, 'foundation', 'apply', 'a'*64, 'CHG-1')
        self.assertEqual(self.state['stages']['foundation']['status'], 'apply-failed')
        with self.assertRaises(ValueError): o.execute(self.run, self.state, 'foundation', 'plan')
        with self.assertRaises(ValueError): o.require_next(self.state, 'foundation-check')

    @patch('orchestrate.subprocess.run')
    def test_plan_failure_retry(self, mock):
        mock.return_value = SimpleNamespace(returncode=1)
        with self.assertRaises(RuntimeError): o.execute(self.run, self.state, 'foundation', 'plan')
        self.assertEqual(self.state['stages']['foundation']['status'], 'plan-failed')
        with self.assertRaises(RuntimeError): o.execute(self.run, self.state, 'foundation', 'plan')
        self.assertEqual(len(self.state['events']), 4)

    def test_report_escapes(self):
        self.state['stages']['foundation']['approval'] = '<script>alert(1)</script>'
        report = o.report(self.state)
        self.assertIn('&lt;script&gt;', report)
        self.assertNotIn('<script>', report)
        self.assertIn('0/4', report)

    @patch('orchestrate.revision', return_value='abc')
    def test_manifest_changed(self, _):
        for name in ['customer.tfvars.json', 'backend.hcl', 'handoffs.json']:
            (self.run / 'prepared' / name).write_text('{}')
        (self.run / 'customer.json').write_text('{}')
        o.save(self.run / 'state.json', self.state)
        o.save(self.run / 'manifest.json', o.manifest(self.run))
        self.assertEqual(o.load(self.run), self.state)
        (self.run / 'customer.json').write_text('{"changed": true}')
        with self.assertRaises(ValueError): o.load(self.run)


if __name__ == '__main__':
    unittest.main()
