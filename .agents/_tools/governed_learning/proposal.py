"""Produce an existing governed plan draft; never decide, persist or apply."""
from pathlib import Path
from governed_reasoning.authority import inspect_authority
from governed_reasoning.contracts import validate_artifact
from governed_reasoning.service import GovernedReasoningService
from governed_learning import recurrence
from governed_learning.inputs import committed_bytes, git, sha
from governed_learning.router_eval import AGENT_ROOT, unknown

CORPUS = '.agents/_tools/governed_learning/fixtures/router-sem-01.json'


def propose(request, policy, *, current_intent_sha256, current_approval_sha256=None,
            approval_required=False, transaction_gates_valid=True, constitution_conflict=False):
    """Caller supplies existing governed authority; output is not a decision.

    Only shipped-source repository evidence is supported. No caller text is echoed
    except schema-bounded opaque option/evidence IDs used by the governed contract.
    """
    try:
        if validate_artifact('request', request) or validate_artifact('policy', policy):
            return unknown('PROPOSAL_REQUEST_INVALID')
        observation=recurrence.run()
        if not observation['ok']: return unknown('PROPOSAL_EVIDENCE_UNAVAILABLE')
        refs=[r for r in request['evidence'] if r['reference']==CORPUS]
        if len(refs)!=1 or refs[0]['kind'] != 'git-blob' or refs[0]['sha256'] != observation['source_sha256']['corpus']:
            return unknown('PROPOSAL_EVIDENCE_MISMATCH')
        root=AGENT_ROOT.parent; data,head=committed_bytes(root,CORPUS)
        if sha(data)!=refs[0]['sha256']: return unknown('PROPOSAL_EVIDENCE_MISMATCH')
        git(root,'merge-base','--is-ancestor',refs[0]['git_commit'],head)
        if git(root,'rev-parse',refs[0]['git_commit']+':'+CORPUS) != git(root,'hash-object','--stdin',input_data=data):
            return unknown('PROPOSAL_EVIDENCE_MISMATCH')
        refid=refs[0]['evidence_id']
        draft={'steps':[{'step_id':'review-routing-evidence',
            'action':'Review synthetic routing mismatches and compare held-out negation and positive controls before considering any behavioral change.',
            'depends_on':[], 'acceptance':['Keep field prevalence and causal improvement unknown; preserve authority and require governed decision before mutation.'],
            'evidence_refs':[refid]}],
            'alternatives':[{'option_id':o['option_id'],'status':'candidate',
                'rationale':'Caller-owned alternative remains subject to governed evidence and risk review.'} for o in request['options']],
            'uncertainties':['Synthetic evidence does not identify real-world causal effect.',
                'Expected labels are correlated with evaluator authorship; independent human review is unknown.',
                'No routing policy change is authorized by this proposal.'], 'confidence':'medium'}
        service=GovernedReasoningService(AGENT_ROOT)
        result=service.normalize_plan(request,policy,inspect_authority(AGENT_ROOT),draft,
            current_intent_sha256=current_intent_sha256,current_approval_sha256=current_approval_sha256,
            approval_required=approval_required,transaction_gates_valid=transaction_gates_valid,
            constitution_conflict=constitution_conflict)
        return {**result,'authority':'advisory-only','proposal_is_decision':False,
                'persistence_performed':False,'source_sha256':observation['source_sha256']}
    except Exception:
        return unknown('PROPOSAL_UNAVAILABLE')
