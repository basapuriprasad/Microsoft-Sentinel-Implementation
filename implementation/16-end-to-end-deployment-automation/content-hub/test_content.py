import unittest
from unittest.mock import patch
from content import package_op, rule_op, workspace, list_items, digest

BASE = 'https://management.azure.com/example'
ID = '11111111-1111-4111-8111-111111111111'


class Tests(unittest.TestCase):
    def setUp(self):
        self.sel = {'id': 'sample.solution', 'version': '1.0.0'}
        self.package = {'name': self.sel['id'], 'properties': dict(contentId=self.sel['id'], contentProductId='product', contentKind='Solution', version='1.0.0', displayName='Example')}
        self.rule = {'id': ID, 'version': '1.0.0', 'enabled': False}
        self.template = {'name': ID, 'kind': 'Scheduled', 'properties': dict(status='Available', version='1.0.0', displayName='Example rule', query='SigninLogs', severity='Medium', queryFrequency='PT1H', queryPeriod='PT1H', triggerOperator='GreaterThan', triggerThreshold=0, entityMappings=[], requiredDataConnectors=[{'connectorId': 'Example', 'dataTypes': ['SigninLogs']}])}

    def test_package(self):
        self.assertEqual(package_op(BASE, self.sel, [self.package], [])['body']['properties']['contentProductId'], 'product')

    def test_package_version(self):
        self.sel['version'] = '2.0.0'
        with self.assertRaises(ValueError): package_op(BASE, self.sel, [self.package], [])

    def test_installed(self):
        self.assertIsNone(package_op(BASE, self.sel, [self.package], [{'name': self.sel['id'], 'properties': {'installedVersion': '1.0.0'}}]))

    def test_no_upgrade(self):
        with self.assertRaises(ValueError): package_op(BASE, self.sel, [self.package], [{'name': self.sel['id'], 'properties': {'installedVersion': '0.9.0'}}])

    def test_rule(self):
        op, tables = rule_op(BASE, self.rule, [self.template], [], {'SigninLogs'})
        self.assertEqual(tables, ['SigninLogs'])
        self.assertFalse(op['body']['properties']['enabled'])
        self.assertEqual(op['body']['properties']['alertRuleTemplateName'], ID)

    def test_unapproved_table(self):
        with self.assertRaises(ValueError): rule_op(BASE, self.rule, [self.template], [], {'AzureActivity'})

    def test_missing_dependencies(self):
        self.template['properties']['requiredDataConnectors'] = []
        with self.assertRaises(ValueError): rule_op(BASE, self.rule, [self.template], [], {'SigninLogs'})

    def test_wrong_kind(self):
        self.template['kind'] = 'Fusion'
        with self.assertRaises(ValueError): rule_op(BASE, self.rule, [self.template], [], {'SigninLogs'})

    def test_duplicate(self):
        with self.assertRaises(ValueError): rule_op(BASE, self.rule, [self.template], [{'name': 'other', 'properties': {'alertRuleTemplateName': ID}}], {'SigninLogs'})

    def test_version(self):
        self.rule['version'] = '2.0.0'
        with self.assertRaises(ValueError): rule_op(BASE, self.rule, [self.template], [], {'SigninLogs'})

    def test_placeholder(self):
        with self.assertRaises(ValueError): workspace(dict(tenant_id='00000000-0000-0000-0000-000000000000', subscription_id=ID, name_prefix='example', environment='dev'))

    @patch('content.az')
    def test_pagination(self, mock):
        mock.side_effect = [{'value': [1], 'nextLink': BASE + '/alertRules?page=2'}, {'value': [2]}]
        self.assertEqual(list_items(BASE, 'alertRules', ID), [1, 2])

    @patch('content.az')
    def test_reject_external_page(self, mock):
        mock.return_value = {'value': [], 'nextLink': 'https://example.invalid/example/alertRules'}
        with self.assertRaises(ValueError): list_items(BASE, 'alertRules', ID)

    def test_hash_changes(self):
        self.assertNotEqual(digest({'enabled': True}), digest({'enabled': False}))


if __name__ == '__main__':
    unittest.main()
