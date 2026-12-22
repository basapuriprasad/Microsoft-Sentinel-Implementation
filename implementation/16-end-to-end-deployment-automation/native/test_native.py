import copy
import json
import unittest
from pathlib import Path
from native import configuration, diagnostic_operation, rule_operation, ENTRA, DIAG


class NativeTests(unittest.TestCase):
    def setUp(self):
        self.sub = '22222222-2222-4222-8222-222222222222'
        self.c = dict(subscription_id=self.sub, tenant_id='11111111-1111-4111-8111-111111111111', name_prefix='example', environment='dev', activity_export=True, analytics_create=False)
        self.n = json.loads(Path('native.example.json').read_text())
        self.ws = configuration(self.c, self.n)[2]

    def test_defaults(self):
        self.assertEqual(configuration(self.c, self.n)[3], [])

    def test_entra(self):
        self.n['entra'] = True
        self.assertEqual(configuration(self.c, self.n)[3][0][1], ENTRA)

    def test_other_subscription(self):
        self.n['vault_ids'] = ['/subscriptions/other/resourceGroups/rg/providers/Microsoft.KeyVault/vaults/v']
        with self.assertRaises(ValueError): configuration(self.c, self.n)

    def test_wrong_storage_scope(self):
        self.n['blob_service_ids'] = [f'/subscriptions/{self.sub}/resourceGroups/rg/providers/Microsoft.Storage/storageAccounts/example']
        with self.assertRaises(ValueError): configuration(self.c, self.n)

    def test_rule_without_source(self):
        self.n['rules'] = ['signin-failures']
        with self.assertRaises(ValueError): configuration(self.c, self.n)

    def test_xdr_requires_selection(self):
        self.n['xdr_tables'] = ['EmailEvents']
        with self.assertRaises(ValueError): configuration(self.c, self.n)

    def test_legacy_rule_overlap(self):
        self.c['analytics_create'] = True
        self.n['rules'] = ['activity-policy-delete']
        with self.assertRaises(ValueError): configuration(self.c, self.n)

    def test_diagnostic_create(self):
        op = diagnostic_operation([], '/example', DIAG, ['AuditEvent'], self.ws)
        self.assertEqual(op['body']['properties']['logAnalyticsDestinationType'], 'Dedicated')

    def test_existing_destination(self):
        items = [{'name': 'other', 'properties': {'workspaceId': self.ws}}]
        with self.assertRaises(ValueError): diagnostic_operation(items, '/example', DIAG, ['AuditEvent'], self.ws)

    def test_existing_exact(self):
        props = diagnostic_operation([], '/example', DIAG, ['AuditEvent'], self.ws)['body']['properties']
        self.assertIsNone(diagnostic_operation([{'name': 'sentinel-native-v1', 'properties': props}], '/example', DIAG, ['AuditEvent'], self.ws))

    def test_existing_conflict(self):
        items = [{'name': 'sentinel-native-v1', 'properties': {'workspaceId': '/other'}}]
        with self.assertRaises(ValueError): diagnostic_operation(items, '/example', DIAG, ['AuditEvent'], self.ws)

    def test_rule_disabled(self):
        op = rule_operation('signin-failures', self.ws, False)
        self.assertFalse(op['body']['properties']['enabled'])
        self.assertTrue(op['body']['properties']['query'].startswith('SigninLogs |'))
        self.assertEqual(op['url'], rule_operation('signin-failures', self.ws, True)['url'])


if __name__ == '__main__':
    unittest.main()
