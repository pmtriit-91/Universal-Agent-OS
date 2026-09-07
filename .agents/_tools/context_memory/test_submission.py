"""Submission never retries ambiguity, overwrites existing IDs, or hides lateness."""
import json
from pathlib import Path
import runpy
import sys
import tempfile
from unittest.mock import patch

TOOLS=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(TOOLS))
import agent_os_context_memory as engine
from context_memory import submission


def main():
    support=runpy.run_path(str(TOOLS/'test-context-memory.py'));checks=[]
    with tempfile.TemporaryDirectory(prefix='aos19-submit-') as temp:
        s=support['fixture'](Path(temp));support['initialize'](s)
        proposal=support['evidence_proposal']('new-record','hot','guardrail','user-confirmed')
        checks.append(('confirm-required',s.submit_record(proposal,False)['reason_codes']==['WRITE_CONFIRMATION_REQUIRED']))
        checks.append(('invalid-bound',s.submit_record(proposal,True,deadline_seconds=float('nan'))['reason_codes']==['CONTEXT_SUBMISSION_BOUND_INVALID']))
        result=s.submit_record(proposal,True)
        checks.append(('actual-effect',result['ok'] and result['submission']['attempts']==1))
        receipts=len(list(s.receipts.glob('*.json')))
        duplicate=s.submit_record(proposal,True)
        checks.append(('duplicate-no-overwrite',duplicate['reason_codes']==['CONTEXT_RECORD_ALREADY_EXISTS'] and len(list(s.receipts.glob('*.json')))==receipts))
        other=dict(proposal,id='second-record')
        real_apply=s.apply;calls=[]
        def stale_once(plan,confirm):
            calls.append(plan)
            if len(calls)==1:
                rival=s.plan_upsert(dict(proposal,id='concurrent-record'))
                assert real_apply(rival['plan']['plan_id'],True)['ok']
            return real_apply(plan,confirm)
        with patch.object(s,'apply',side_effect=stale_once):
            result=s.submit_record(other,True)
        checks.append(('pre-effect-conflict-fresh-plan',result['ok'] and len(calls)==2 and calls[0]!=calls[1]))
        other=dict(proposal,id='unknown-record')
        with patch.object(s,'apply',return_value={'ok':False,'reason_codes':['APPLY_FAILED']}) as apply:
            result=s.submit_record(other,True)
            checks.append(('ambiguous-failure-no-retry',not result['ok'] and apply.call_count==1))
        lock=s.acquire_lock()
        try:
            result=s.submit_record(other,True,max_attempts=1)
        finally:s.release_lock(lock)
        checks.append(('busy-bound-preserved',not result['ok'] and result['submission']['attempts']==1))
        with patch.object(submission.recovery,'pending',return_value=True),patch.object(s,'apply') as apply:
            result=s.submit_record(other,True)
            checks.append(('recovery-not-blindly-replayed',result['reason_codes']==['CONTEXT_RECOVERY_REQUIRED'] and not apply.called))
    result={'ok':all(v for _,v in checks),'total':len(checks),'cases':checks}
    print(json.dumps(result));return 0 if result['ok'] else 2


if __name__=='__main__':raise SystemExit(main())
