import copy
import json
import unittest
from pathlib import Path
from prepare import render, reject_destructive


class Tests(unittest.TestCase):
    def setUp(self):
        self.c = json.loads(Path('customer.example.json').read_text())
        self.c.update(tenant_id='11111111-1111-4111-8111-111111111111',
                      subscription_id='22222222-2222-4222-8222-222222222222')
        self.c['backend']['storage_account_name'] = 'examplestate123'

    def test_defaults(self):
        v, b, h = render(self.c)
        self.assertFalse(v['analytics_create'])
        self.assertTrue(b['use_azuread_auth'])
        self.assertFalse(h['verified'])

    def test_placeholder(self):
        self.c['tenant_id'] = '00000000-0000-0000-0000-000000000000'
        with self.assertRaises(ValueError): render(self.c)

    def test_extra_secret(self):
        self.c['client_secret'] = 'not-allowed'
        with self.assertRaises(ValueError): render(self.c)

    def test_backend_key(self):
        self.c['backend']['key'] = 'prod.tfstate'
        with self.assertRaises(ValueError): render(self.c)

    def test_bad_retention(self):
        self.c['retention_days'] = 10
        with self.assertRaises(ValueError): render(self.c)

    def test_flag_type(self):
        self.c['components']['activity_export'] = 'false'
        with self.assertRaises(ValueError): render(self.c)

    def test_analytics_dependency(self):
        self.c['components']['analytics_enable'] = True
        with self.assertRaises(ValueError): render(self.c)

    def test_create_dependency(self):
        self.c['components']['analytics_create'] = True
        with self.assertRaises(ValueError): render(self.c)

    def test_other_subscription(self):
        self.c['components']['linux_collection'] = True
        self.c['linux_machine_ids']['vm'] = '/subscriptions/11111111-1111-4111-8111-111111111111/resourceGroups/rg/providers/Microsoft.Compute/virtualMachines/vm'
        with self.assertRaises(ValueError): render(self.c)

    def test_handoff(self):
        self.c['handoffs'] = ['unknown']
        with self.assertRaises(ValueError): render(self.c)

    def test_safe_plan(self):
        reject_destructive({'resource_changes': [{'address': 'example', 'change': {'actions': ['create']}}]})

    def test_replacement(self):
        with self.assertRaises(ValueError): reject_destructive({'resource_changes': [{'address': 'example', 'change': {'actions': ['delete', 'create']}}]})

    def test_missing_plan_changes(self):
        with self.assertRaises(ValueError): reject_destructive({})


if __name__ == '__main__':
    unittest.main()
