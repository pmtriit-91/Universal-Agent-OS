"""Seven integration tests for proposal and existing authority gates."""
import copy,hashlib,json,sys,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from governed_learning import proposal as p
from governed_learning.inputs import git
from governed_reasoning.test_planning import fixtures
from governed_reasoning.contracts import content_hash,validate_artifact
from governed_reasoning.service import GovernedReasoningService


class ProposalTests(unittest.TestCase):
    def setUp(self):
        _,self.policy,self.request,_=fixtures()
        data=(p.AGENT_ROOT.parent/p.CORPUS).read_bytes()
        self.request['evidence'][0].update(reference=p.CORPUS,sha256=hashlib.sha256(data).hexdigest(),git_commit=git(p.AGENT_ROOT.parent,'rev-parse','HEAD'))
        self.request['content_sha256']=content_hash(self.request)
    def run_proposal(self,**args):
        return p.propose(self.request,self.policy,current_intent_sha256='0'*64,**args)
    def test_existing_contract_and_no_persist(self):
        with patch.object(GovernedReasoningService,'apply_receipt',side_effect=AssertionError('no writes')),patch.object(GovernedReasoningService,'plan_receipt',side_effect=AssertionError('no writes')):
            r=self.run_proposal();self.assertTrue(r['ok']);self.assertEqual(validate_artifact('plan',r['plan']),[])
            self.assertFalse(r['proposal_is_decision']);self.assertFalse(r['persistence_performed'])
    def test_intent_mismatch(self):
        r=p.propose(self.request,self.policy,current_intent_sha256='f'*64)
        self.assertFalse(r['ok']);self.assertIn('INTENT_AUTHORITY_MISMATCH',r['reason_codes'])
    def test_approval_gate(self):
        r=self.run_proposal(approval_required=True);self.assertFalse(r['ok']);self.assertIn('APPROVAL_REQUIRED',r['reason_codes'])
    def test_transaction_gate(self):
        r=self.run_proposal(transaction_gates_valid=False);self.assertFalse(r['ok']);self.assertIn('TRANSACTION_GATE_INVALID',r['reason_codes'])
    def test_evidence_mismatch(self):
        self.request['evidence'][0]['sha256']='0'*64;self.request['content_sha256']=content_hash(self.request)
        self.assertFalse(self.run_proposal()['ok'])
    def test_invalid_private_request(self):
        self.request['secret']='PRIVATE_CANARY';r=self.run_proposal();self.assertFalse(r['ok']);self.assertNotIn('PRIVATE_CANARY',json.dumps(r))
    def test_existing_challenge_path(self):
        r=self.run_proposal();self.assertTrue(r['ok']);plan=r['plan']
        draft={'critic_relation':'correlated','findings':[], 'counterexamples':['Oracle labels may misinterpret intent.'],
               'limitations':['Synthetic-only evidence.'],'recommended_disposition':'proceed'}
        result=GovernedReasoningService(p.AGENT_ROOT).normalize_challenge(self.request,plan,self.policy,draft,expected_authority_sha256=plan['authority_sha256'])
        self.assertFalse(result['ok']);self.assertIn('CORRELATED_CRITIC_CANNOT_CLEAR',result['reason_codes'])
        draft['recommended_disposition']='escalate'
        draft['findings']=[{'finding_id':'oracle-correlation','category':'evidence','severity':'minor','claim':'Expected labels share authorship with evaluator.','evidence_refs':['source-1'],'remediation':'Obtain review before behavioral change.'}]
        result=GovernedReasoningService(p.AGENT_ROOT).normalize_challenge(self.request,plan,self.policy,draft,expected_authority_sha256=plan['authority_sha256'])
        self.assertTrue(result['ok']);self.assertEqual(validate_artifact('challenge',result['challenge']),[])


if __name__=='__main__':unittest.main()
