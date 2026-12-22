import unittest
from monitoring import (csv_rows, watchlist_op, workbook_op, health_op, cost_summary,
                        scope, validate_config, requirements, digest)

WS = '/subscriptions/22222222-2222-4222-8222-222222222222/resourceGroups/rg-example-dev-security/providers/Microsoft.OperationalInsights/workspaces/law-example-dev-security'
RG = WS.split('/providers/')[0]
HEADER = 'SourceKey,SourceType,Enabled,MaxSilenceMinutes,Owner\n'


class Tests(unittest.TestCase):
    def setUp(self):
        self.cfg = dict(workbooks=[], watchlists={}, health_rules=[], approved_tables=['Usage'], cost_rate_per_gb=None, currency='INR')

    def test_csv(self):
        rows = csv_rows('health-expected-sources', HEADER + '123456789012,AWS,true,120,Cloud\n')
        self.assertEqual(rows[0]['Enabled'], 'true')

    def test_duplicate_key(self):
        with self.assertRaises(ValueError):
            csv_rows('health-expected-sources', HEADER + 'fw01,CEF,true,30,Team\nFW01,CEF,false,30,Team\n')

    def test_csv_headers(self):
        with self.assertRaises(ValueError): csv_rows('vip-users', 'UPN,Owner\na,Team\n')

    def test_threshold(self):
        with self.assertRaises(ValueError): csv_rows('health-expected-sources', HEADER + '123456789012,AWS,true,15,Team\n')

    def test_aws_identity(self):
        with self.assertRaises(ValueError): csv_rows('health-expected-sources', HEADER + '123,AWS,true,120,Team\n')

    def test_malformed_row(self):
        with self.assertRaises(ValueError): csv_rows('vip-users', 'UserPrincipalName,BusinessRole,Owner\na,b\n')

    def test_watchlist_body(self):
        raw = 'UserPrincipalName,BusinessRole,Owner\na@example.invalid,VIP,Team\n'
        op = watchlist_op(WS, 'vip-users', raw)
        self.assertEqual(op['body']['properties']['rawContent'], raw)
        self.assertEqual(op['body']['properties']['itemsSearchKey'], 'UserPrincipalName')

    def test_workbook_rebind(self):
        import json
        book = {'version': 'Notebook/1.0', 'items': [{'type': 3, 'content': {'queryType': 0, 'resourceType': 'microsoft.operationalinsights/workspaces', 'query': "_GetWatchlist('lab-vip-users')", 'crossComponentResources': ['/example']}}]}
        op, queries = workbook_op(RG, WS, 'centralindia', 'identity-monitoring', book)
        saved = json.loads(op['body']['properties']['serializedData'])
        self.assertEqual(saved['items'][0]['content']['crossComponentResources'], [WS])
        self.assertEqual(saved['fallbackResourceIds'], [WS])
        self.assertEqual(queries, ["_GetWatchlist('vip-users')"])
        self.assertEqual(book['items'][0]['content']['crossComponentResources'], ['/example'])

    def test_health_disabled(self):
        template = {'resources': [{'name': "[concat(parameters('workspaceName'), '/Microsoft.SecurityInsights/', guid(resourceId('Microsoft.OperationalInsights/workspaces',parameters('workspaceName')),parameters('deploymentLabel'),'connector-failure'))]", 'kind': 'Scheduled', 'properties': {'enabled': True, 'query': 'SentinelHealth'}}]}
        self.assertFalse(health_op(WS, 'connector-failure', template)['body']['properties']['enabled'])

    def test_cost(self):
        result = cost_summary([{'GB': 2.5}, {'GB': 1.5}], 100, 'INR')
        self.assertEqual(result['illustrative_ingestion_cost'], 400)
        self.assertFalse(result['is_invoice'])

    def test_no_cost_when_unknown(self):
        self.assertIsNone(cost_summary([{'GB': 1}], None, 'INR')['illustrative_ingestion_cost'])
        self.assertIsNone(cost_summary([], 100, 'INR')['illustrative_ingestion_cost'])

    def test_invalid_rate(self):
        with self.assertRaises(ValueError): cost_summary([], float('nan'), 'INR')

    def test_requirements(self):
        with self.assertRaises(ValueError): requirements(self.cfg, 'identity-monitoring', {'vip-users'})
        self.cfg['approved_tables'] = ['SigninLogs', 'AuditLogs']
        with self.assertRaises(ValueError): requirements(self.cfg, 'identity-monitoring', set())
        requirements(self.cfg, 'identity-monitoring', {'vip-users'})

    def test_health_inventory_required(self):
        self.cfg['approved_tables'] = ['Heartbeat']
        with self.assertRaises(ValueError): requirements(self.cfg, 'ama-heartbeat-missing', set(), health=True)

    def test_scope(self):
        c = dict(tenant_id='11111111-1111-4111-8111-111111111111', subscription_id='22222222-2222-4222-8222-222222222222', name_prefix='example', environment='dev')
        self.assertEqual(scope(c)[3], WS)
        c['tenant_id'] = '00000000-0000-0000-0000-000000000000'
        with self.assertRaises(ValueError): scope(c)

    def test_selection(self):
        validate_config(self.cfg)
        self.cfg['workbooks'] = ['cost-usage', 'cost-usage']
        with self.assertRaises(ValueError): validate_config(self.cfg)

    def test_digest_changes(self):
        self.assertNotEqual(digest({'rawContent': 'a'}), digest({'rawContent': 'b'}))


if __name__ == '__main__':
    unittest.main()
