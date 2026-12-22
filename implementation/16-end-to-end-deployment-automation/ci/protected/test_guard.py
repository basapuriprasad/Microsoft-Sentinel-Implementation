import copy
import tempfile
import unittest
import zipfile
from pathlib import Path
from guard import context, validate_scope, inspect, binding, pack, unpack, sha

ENV = dict(REPO_PRIVATE='true', GITHUB_REF='refs/heads/main', GITHUB_RUN_ATTEMPT='1', TARGET='dev', GITHUB_SHA='a'*40, GITHUB_RUN_ID='123', GITHUB_REPOSITORY='example/private', ARM_TENANT_ID='tenant', ARM_SUBSCRIPTION_ID='subscription', CHANGE_REFERENCE='CHG-1')
CFG = dict(environment='dev', tenant_id='tenant', subscription_id='subscription', backend={'container_name': 'tfstate-dev'}, components={'analytics_enable': False})
ACCOUNT = dict(tenantId='tenant', id='subscription', environmentName='AzureCloud')


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.source = self.root / 'source'
        self.dest = self.root / 'dest'
        self.source.mkdir()
        self.dest.mkdir()
        for d in (self.source, self.dest):
            (d / 'customer.tfvars.json').write_text('{}')
            (d / 'backend.hcl').write_text('key = "dev"')
        self.lock = self.root / 'lock'
        self.lock.write_text('provider lock')
        (self.source / 'approved.tfplan').write_bytes(b'plan bytes')
        (self.source / 'review.txt').write_text('review text')
        self.bundle = self.root / 'plan.zip'

    def sealed(self):
        return pack(self.source, binding(ENV, self.source, self.lock), self.bundle)

    def test_scope(self):
        self.assertEqual(validate_scope(CFG, ENV, ACCOUNT)['target'], 'dev')

    def test_public(self):
        with self.assertRaises(ValueError): context(dict(ENV, REPO_PRIVATE='false'))

    def test_branch(self):
        with self.assertRaises(ValueError): context(dict(ENV, GITHUB_REF='refs/heads/other'))

    def test_rerun(self):
        with self.assertRaises(ValueError): context(dict(ENV, GITHUB_RUN_ATTEMPT='2'))

    def test_wrong_environment(self):
        with self.assertRaises(ValueError): validate_scope(CFG, dict(ENV, TARGET='prod'), ACCOUNT)

    def test_wrong_account(self):
        with self.assertRaises(ValueError): validate_scope(CFG, ENV, dict(ACCOUNT, id='other'))

    def test_backend_isolation(self):
        c = copy.deepcopy(CFG)
        c['backend']['container_name'] = 'tfstate-prod'
        with self.assertRaises(ValueError): validate_scope(c, ENV, ACCOUNT)

    def test_activation(self):
        c = copy.deepcopy(CFG)
        c['components']['analytics_enable'] = True
        with self.assertRaises(ValueError): validate_scope(c, ENV, ACCOUNT)

    def test_plan(self):
        self.assertEqual(inspect({'resource_changes': [{'change': {'actions': ['create']}}]})['create'], 1)

    def test_replacement(self):
        with self.assertRaises(ValueError): inspect({'resource_changes': [{'change': {'actions': ['delete', 'create']}}]})

    def test_missing_changes(self):
        with self.assertRaises(ValueError): inspect({})

    def test_roundtrip(self):
        expected = self.sealed()
        unpack(self.bundle, self.dest, binding(ENV, self.dest, self.lock), expected)
        self.assertEqual(sha((self.dest / 'approved.tfplan').read_bytes()), expected)

    def test_config_changed(self):
        expected = self.sealed()
        (self.dest / 'backend.hcl').write_text('different')
        with self.assertRaises(ValueError): unpack(self.bundle, self.dest, binding(ENV, self.dest, self.lock), expected)

    def test_commit_changed(self):
        expected = self.sealed()
        with self.assertRaises(ValueError): unpack(self.bundle, self.dest, binding(dict(ENV, GITHUB_SHA='b'*40), self.dest, self.lock), expected)

    def test_digest_changed(self):
        self.sealed()
        with self.assertRaises(ValueError): unpack(self.bundle, self.dest, binding(ENV, self.dest, self.lock), '0'*64)

    def test_extra_member(self):
        expected = self.sealed()
        with zipfile.ZipFile(self.bundle, 'a') as z:
            z.writestr('../unexpected', 'x')
        with self.assertRaises(ValueError): unpack(self.bundle, self.dest, binding(ENV, self.dest, self.lock), expected)

    def test_lock_changed(self):
        expected = self.sealed()
        self.lock.write_text('changed')
        with self.assertRaises(ValueError): unpack(self.bundle, self.dest, binding(ENV, self.dest, self.lock), expected)


if __name__ == '__main__':
    unittest.main()
