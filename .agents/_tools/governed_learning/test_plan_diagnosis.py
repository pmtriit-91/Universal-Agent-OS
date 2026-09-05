"""Eight focused plan/evidence/privacy cases with a real temporary Git repository."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from governed_learning import plan_diagnosis as pd
from governed_learning.inputs import sha
from governed_reasoning.contracts import content_hash
from governed_reasoning.test_planning import fixtures
from governed_reasoning.planning import normalize_plan


def plan_fixture():
    snap, policy, request, draft = fixtures()
    return normalize_plan(request, policy, snap, draft, current_intent_sha256='0'*64)['plan']


class PlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.plan = plan_fixture()

    def test_valid_not_accepted(self):
        r=pd.diagnose(self.plan)
        self.assertTrue(r['ok']);self.assertEqual(r['dimensions']['acceptance'],'UNKNOWN')
        self.assertEqual(r['plan_utility'],'UNKNOWN')

    def test_hash_tamper(self):
        p=copy.deepcopy(self.plan);p['steps'][0]['action']='PRIVATE_CANARY'
        r=pd.diagnose(p);self.assertFalse(r['ok']);self.assertNotIn('PRIVATE_CANARY',json.dumps(r))

    def test_forward_dependency(self):
        p=copy.deepcopy(self.plan);p['steps'][0]['depends_on']=['later'];p['content_sha256']=content_hash(p)
        self.assertIn('PLAN_DEPENDENCY_NOT_PRIOR',pd.diagnose(p)['reason_codes'])

    def test_missing_evidence(self):
        p=copy.deepcopy(self.plan);p['steps'][0]['evidence_refs']=[];p['content_sha256']=content_hash(p)
        self.assertIn('PLAN_STEP_WITHOUT_EVIDENCE_REFERENCE',pd.diagnose(p)['reason_codes'])

    def test_duplicate(self):
        p=copy.deepcopy(self.plan);p['steps']*=2;p['content_sha256']=content_hash(p)
        self.assertIn('PLAN_DUPLICATE_STEP',pd.diagnose(p)['reason_codes'])

    def test_unknown_and_secret_payloads(self):
        for p in [None,[],{'secret':'PRIVATE_CANARY'}]:
            r=pd.diagnose(p);self.assertFalse(r['ok']);self.assertNotIn('PRIVATE_CANARY',json.dumps(r))

    def test_path_escape(self):
        self.assertFalse(pd.run(Path('.'),'../PRIVATE_CANARY','0'*64)['ok'])

    def test_committed_current_and_drift(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);rel='.agents/project/reasoning/receipts/'+self.plan['receipt_id']+'.json'
            path=root/rel;path.parent.mkdir(parents=True);path.write_text(json.dumps(self.plan))
            binding=root/'.agents/project/project-binding.json';binding.write_text(json.dumps({'project_id':self.plan['project_id']}))
            def git(*args): subprocess.run(['git','-C',name,*args],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            git('init');git('add','.');git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-m','fixture')
            hashed=sha(path.read_bytes());self.assertTrue(pd.run(root,rel,hashed)['ok'])
            self.assertFalse(pd.run(root,rel,'0'*64)['ok'])
            path.write_text('{}');self.assertFalse(pd.run(root,rel,hashed)['ok'])
            path.unlink();path.symlink_to(binding);self.assertFalse(pd.run(root,rel,hashed)['ok'])


if __name__=='__main__':unittest.main()
