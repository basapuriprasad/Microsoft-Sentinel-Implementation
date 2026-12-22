import unittest
from soar import scope, worker_parameters, rule_operation, incident_parent, digest

ID = '11111111-1111-4111-8111-111111111111'
SUB = '22222222-2222-4222-8222-222222222222'
C = dict(tenant_id=ID, subscription_id=SUB, name_prefix='example', environment='dev')
CFG = dict(playbook_resource_group='rg-playbooks', workers=[], rules=[])


class Tests(unittest.TestCase):
    def setUp(self):
        self.tenant, _, self.ws, self.rg = scope(C, CFG)
        self.item = dict(key='triage-high', order=100, severity='High', analytics_rule_ids=[ID], parent_name='')
        self.parent = {'id': self.rg + '/providers/Microsoft.Logic/workflows/parent', 'identity': {'type': 'SystemAssigned', 'principalId': ID}, 'properties': {'definition': {'triggers': {'incident': {'type': 'ApiConnectionWebhook', 'inputs': {'path': '/incident-creation', 'host': {'connection': {'name': "@parameters('$connections')['azuresentinel']['connectionId']"}}}}}}}}
        self.parent['properties']['parameters'] = {'$connections': {'value': {'azuresentinel': {'id': '/providers/Microsoft.Web/locations/centralindia/managedApis/azuresentinel', 'connectionProperties': {'authentication': {'type': 'ManagedServiceIdentity'}}}}}}

    def op(self, existing=(), parent=None):
        return rule_operation(self.item, self.ws, self.rg, self.tenant, existing, parent)

    def test_scope(self):
        self.assertIn(SUB, self.ws)

    def test_shared_group(self):
        with self.assertRaises(ValueError): scope(C, dict(CFG, playbook_resource_group='rg-example-dev-security'))

    def test_enrichment_defaults(self):
        p = worker_parameters(dict(kind='enrichment', name='worker', settings={}), 'centralindia', ID)
        self.assertTrue(p['dryRun'])
        self.assertEqual(p['allowedUserIds'], [])

    def test_cannot_override_dry_run(self):
        with self.assertRaises(ValueError): worker_parameters(dict(kind='enrichment', name='worker', settings={'dryRun': False}), 'centralindia', ID)

    def test_containment_rejected(self):
        with self.assertRaises(ValueError): worker_parameters(dict(kind='containment', name='worker', settings={}), 'centralindia', ID)

    def test_disabled_task_rule(self):
        props = self.op()['body']['properties']
        self.assertFalse(props['triggeringLogic']['isEnabled'])
        self.assertEqual(props['actions'][0]['actionType'], 'AddIncidentTask')

    def test_missing_analytics_scope(self):
        self.item['analytics_rule_ids'] = []
        with self.assertRaises(ValueError): self.op()

    def test_duplicate_order(self):
        with self.assertRaises(ValueError): self.op([{'name': 'other', 'properties': {'displayName': 'Other', 'order': 100}}])

    def test_native_parent(self):
        self.item['parent_name'] = 'parent'
        op = self.op(parent=self.parent)
        self.assertEqual(op['body']['properties']['actions'][1]['actionType'], 'RunPlaybook')
        self.assertEqual(op['parent_definition_sha256'], incident_parent(self.parent))

    def test_http_worker_rejected(self):
        self.parent['properties']['definition']['triggers']['incident']['type'] = 'Request'
        with self.assertRaises(ValueError): incident_parent(self.parent)

    def test_parent_outside_scope(self):
        self.item['parent_name'] = 'other'
        with self.assertRaises(ValueError): self.op(parent=self.parent)

    def test_wrong_connector(self):
        self.parent['properties']['parameters']['$connections']['value']['azuresentinel']['id'] = '/managedApis/office365'
        with self.assertRaises(ValueError): incident_parent(self.parent)

    def test_hash_changes(self):
        before = digest(self.op())
        self.item['order'] = 101
        self.assertNotEqual(before, digest(self.op()))


if __name__ == '__main__':
    unittest.main()
