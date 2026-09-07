"""Real-service admission reserves one terminal slot for each eligible task."""
import json
from pathlib import Path
import sys
import tempfile

TOOLS=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(TOOLS/'scale_resilience'))
from boundaries import initialize, history, install
import agent_os_context_memory as engine
from context_memory import task_ledger


def main():
    checks=[]
    proposal={'id':'reserve-one','title':'Reserve terminal capacity','owner':'codex',
              'scope':['README.md'],'evidence':[]}
    with tempfile.TemporaryDirectory(prefix='aos19-reserve-') as temporary:
        s=initialize(Path(temporary));assert history(s,4096)['ok']
        denied=s.plan_claim_task(proposal)
        checks.append(('full-history-reject',denied.get('reason_codes')==['TASK_TERMINAL_CAPACITY_EXHAUSTED']))
        assert history(s,4095)['ok']
        p=s.plan_claim_task(proposal);checks.append(('last-slot-admit',p.get('ok') is True))
        applied=s.apply(p['plan']['plan_id'],True);checks.append(('last-slot-apply',applied.get('ok') is True))
        denied=s.plan_claim_task(dict(proposal,id='reserve-two',scope=['elsewhere']))
        checks.append(('reserved-slot-unavailable',denied.get('reason_codes')==['TASK_TERMINAL_CAPACITY_EXHAUSTED']))
        handoff=s.plan_handoff({'task_id':proposal['id'],'from_owner':'codex','to_owner':None,
            'verified_outcomes':['Canonical admission verified.'],'unresolved_risks':[],
            'next_action':'No new admission at full history.','evidence':['README.md']})
        checks.append(('reserved-task-can-finish',handoff.get('ok') is True and s.apply(handoff['plan']['plan_id'],True).get('ok') is True))
        ledger=s.document(engine.TASKS_REL,{})
        records,errors=task_ledger.v2_history(s,ledger)
        checks.append(('effect-and-history-preserved',len(records)==4096 and not errors
                       and sum(r['id']=='reserve-one' for r in records)==1 and not ledger['tasks']))
        # Demonstrate persisted malformed/old overcommit is never silently FRESH.
        task={'id':'legacy-overcommit','title':'Legacy task','owner':'codex','scope':['README.md'],
              'base_commit':s.head(),'status':'blocked','claimed_at':'2026-07-19T09:00:00Z',
              'updated_at':'2026-07-19T09:00:00Z','evidence':[]}
        ledger['tasks']=[task];install(s,s.current_stores(),ledger)
        health=s.quick_doctor() if hasattr(s,'quick_doctor') else __import__('context_memory.health',fromlist=['quick_doctor']).quick_doctor(s)
        checks.append(('overcommitted-blocked-fails-closed',health['state']=='DEGRADED' and
                       'TASK_LEDGER_V2_TERMINAL_CAPACITY_OVERCOMMITTED' in health['reason_codes']))
    result={'ok':all(v for _,v in checks),'total':len(checks),'cases':checks}
    print(json.dumps(result));return 0 if result['ok'] else 2


if __name__=='__main__':raise SystemExit(main())
