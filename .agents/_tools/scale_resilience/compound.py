"""Finite compound envelope with real crash, kernel contention and explicit recovery."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import time

TOOLS=Path(__file__).resolve().parents[1];sys.path.insert(0,str(TOOLS))
import agent_os_context_memory as engine
from context_memory import task_ledger
from growth import fixture,WORKLOADS,classify,emit
from boundaries import initialize,history
from context_crash import NOW
from continuity_portability.test_supervisor import supervise_command

SUPPORT=runpy.run_path(str(TOOLS/'test-context-memory.py'))
CRASH=TOOLS/'scale_resilience/context_crash.py'


def proposal(identifier,tier='hot'):
    return SUPPORT['evidence_proposal'](identifier,tier,'guardrail' if tier=='hot' else 'decision','user-confirmed')


def interrupted(service,stage):
    prior=service.submit_record(proposal('protected-ack'),True);assert prior['ok']
    pending=service.plan_upsert(proposal('interrupted-work'))['plan']
    child=subprocess.run([sys.executable,'-B',str(CRASH),'--child',str(service.root),
                         '--plan',pending['plan_id'],'--stage',stage],capture_output=True,timeout=30)
    assert child.returncode==73
    return pending,'"event": "ack"' in child.stdout.decode()


def ids(service):
    return [r['id'] for tier in engine.TIERS for r in service.document(engine.TIER_PATHS[tier],{}).get('records',[])]


def records(service):
    return {r['id']:r for tier in engine.TIERS for r in service.document(engine.TIER_PATHS[tier],{}).get('records',[])}


def recovery_child(root,plan,signal):
    service=engine.ContextMemoryService(Path(root),now=NOW);original=engine.atomic_bytes
    def write(path,content):
        original(path,content)
        if path==service.path(engine.HOT_REL):
            Path(signal).write_text('recovery-holds-kernel-lock')
            time.sleep(.4)
            os._exit(74)
    engine.atomic_bytes=write
    service.recover(plan,True)
    return 2


def worker(root,number,mode,proof,plan):
    service=engine.ContextMemoryService(Path(root),now=NOW);outcomes=[];replays=[]
    for i in range(4):
        identifier=f'compound-{number}-{i}'
        if mode=='C3':
            replay=service.apply(plan,True)
            replays.append(replay.get('reason_codes',[]))
        result=service.submit_record(proposal(identifier,'warm'),True,deadline_seconds=25,max_attempts=64)
        predecessor=None
        if mode=='C2' and result.get('reason_codes')==['CONTEXT_RECOVERY_REQUIRED']:
            predecessor=result
            # Explicit successor after actual successful recovery proof; failed work
            # stays in the original denominator. No retry on ambiguous apply failure.
            deadline=time.monotonic()+30
            while not Path(proof).exists() and time.monotonic()<deadline:time.sleep(.03)
            if Path(proof).exists() and json.loads(Path(proof).read_text()).get('ok') is True:
                result=service.submit_record(proposal(identifier,'warm'),True,deadline_seconds=25,max_attempts=64)
        outcomes.append({'id':identifier,'ok':result.get('ok'), 'submission':result.get('submission'),
                         'reasons':result.get('reason_codes',[]),'recovery_predecessor':predecessor,
                         'transaction_id':result.get('receipt',{}).get('transaction_id')})
    print(json.dumps({'outcomes':outcomes,'replays':replays}),flush=True)
    return 0 if all(r['ok'] for r in outcomes) else 2


def probe(label):
    with tempfile.TemporaryDirectory(prefix='aos19-compound-') as temporary:
        base=Path(temporary);started=time.monotonic()
        if label=='C1':
            service=fixture(base,WORKLOADS['medium']);before=records(service)
            pending,_=interrupted(service,'first-write')
            recovered=service.recover(pending['plan_id'],True)
            result=service.submit_record(proposal('interrupted-work'),True)
            after_records=records(service);after=list(after_records)
            ok=(recovered.get('ok') and recovered.get('outcome')=='rolled-back' and result.get('ok')
                and result['submission']['within_deadline'] and all(after_records.get(k)==v for k,v in before.items())
                and after.count('protected-ack')==after.count('interrupted-work')==1
                and service.doctor()['state']=='FRESH')
            return {'ok':ok,'workload':WORKLOADS['medium'],'eligible':['interrupted-work'],
                    'protected_existing_records':len(before)+1,'recovery':recovered['outcome'],
                    'seconds':round(time.monotonic()-started,4)}
        service=initialize(base)
        if label=='C4':
            assert history(service,4095)['ok']
            segment_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in service.path(task_ledger.V2_SEGMENTS_REL).glob('*.json')}
            subprocess.run(['git','add','.'],cwd=service.project_root,check=True,capture_output=True)
            subprocess.run(['git','commit','-qm','acknowledged portable terminal history'],cwd=service.project_root,check=True)
            target=f'{task_ledger.V2_SEGMENTS_REL}/segment-00000000.json'
            before=service.read_bytes(target);sha=hashlib.sha256(before).hexdigest()
            service.path(target).write_bytes(before+b'x')
            ledger=service.document(engine.TASKS_REL,{})
            bad,errors=task_ledger.v2_history(service,ledger)
            claim={'id':'after-history-repair','title':'Continue owner work after verified repair','owner':'codex','scope':['README.md'],'evidence':[]}
            denied=service.plan_claim_task(claim)
            # Explicit Git-backed byte repair from acknowledged source, exact path,
            # after corruption rejection; no guessed content or historical deletion.
            git_path='.agents/'+target
            committed=subprocess.check_output(['git','show','HEAD:'+git_path],cwd=service.project_root)
            assert hashlib.sha256(committed).hexdigest()==sha
            subprocess.run(['git','restore','--source=HEAD','--worktree','--',git_path],cwd=service.project_root,check=True)
            planned=service.plan_claim_task(claim);applied=service.apply(planned['plan']['plan_id'],True)
            terminal=service.plan_handoff({'task_id':claim['id'],'from_owner':'codex','to_owner':None,
                'verified_outcomes':['Verified-source recovery and continuation completed.'],'unresolved_risks':[],
                'next_action':'Stop at capacity.','evidence':['README.md']})
            finished=service.apply(terminal['plan']['plan_id'],True)
            rows,remaining=task_ledger.v2_history(service,service.document(engine.TASKS_REL,{}))
            ok=(not bad and bool(errors) and not denied['ok'] and applied['ok'] and finished['ok']
                and len(rows)==4096 and not remaining and service.read_bytes(target)==before
                and sum(r['id']==claim['id'] for r in rows)==1
                and all(hashlib.sha256((service.path(task_ledger.V2_SEGMENTS_REL)/name).read_bytes()).hexdigest()==value for name,value in segment_hashes.items()))
            return {'ok':ok,'history_segments_before':4095,'history_segments_after':len(rows),
                    'eligible':[claim['id']],'corruption_reasons':[e['code'] for e in errors],
                    'repair':'explicit-authorized-Git-restore-from-verified-HEAD-path',
                    'seconds':round(time.monotonic()-started,4)}
        stage='first-write' if label=='C2' else 'receipt'
        pending,ack=interrupted(service,stage)
        protected=records(service)['protected-ack']
        proof=base/'recovered.json';signal=base/'recovery-started'
        recovery_process=None
        if label=='C2':
            recovery_process=subprocess.Popen([sys.executable,'-B',__file__,'--recover-child',str(service.root),
                '--plan',pending['plan_id'],'--proof',str(signal)])
            deadline=time.monotonic()+10
            while not signal.exists() and time.monotonic()<deadline:time.sleep(.01)
            assert signal.exists()
        eligible=[f'compound-{w}-{i}' for w in range(4) for i in range(4)]
        # Include the interrupted request before dispatch; rollback is not completion.
        interrupted_id='interrupted-work'
        recovered=None
        if label=='C3':
            recovered=service.recover(pending['plan_id'],True)
            assert recovered.get('ok') and recovered.get('outcome')=='finalized'
        children=[subprocess.Popen([sys.executable,'-B',__file__,'--child',str(service.root),'--number',str(w),
            '--case',label,'--proof',str(proof),'--plan',pending['plan_id']],
            stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for w in range(4)]
        if recovery_process:
            assert recovery_process.wait(timeout=10)==74
            recovered=service.recover(pending['plan_id'],True);assert recovered['ok']
            proof.write_text(json.dumps(recovered))
        outcomes=[];replays=[]
        for child in children:
            raw,error=child.communicate(timeout=max(1,110-(time.monotonic()-started)))
            assert raw,error[:200]
            result=json.loads(raw);outcomes.extend(result['outcomes']);replays.extend(result['replays'])
        resumed=None
        if label=='C2':
            resumed=service.submit_record(proposal(interrupted_id),True)
        current=ids(service);acks=[r['transaction_id'] for r in outcomes if r['ok']]
        ok=(len(outcomes)==16 and all(r['ok'] and r['submission']['within_deadline'] for r in outcomes)
            and all(current.count(i)==1 for i in eligible) and len(set(acks))==16
            and current.count('protected-ack')==1 and current.count(interrupted_id)==1
            and records(service)['protected-ack']==protected
            and service.doctor()['state']=='FRESH')
        if label=='C3':
            ok=ok and not ack and len(replays)==16 and all(set(r)<= {'PLAN_NOT_PENDING','TRANSACTION_BUSY','TRANSACTION_LOCK_BUSY'} and r for r in replays)
            final=service.apply(pending['plan_id'],True)
            ok=ok and final.get('reason_codes')==['PLAN_NOT_PENDING']
        else:
            ok=ok and resumed.get('ok') and resumed['submission']['within_deadline']
        return {'ok':bool(ok),'eligible':eligible+[interrupted_id],'denominator':17,
                'concurrent_denominator':16,'outcomes':outcomes,'interrupted_request_completed':True if label=='C3' else resumed.get('ok'),
                'replays':replays,'response_ack_observed':ack,'recovery':recovered,
                'seconds':round(time.monotonic()-started,4)}


def main():
    p=argparse.ArgumentParser();p.add_argument('--case',choices=['C1','C2','C3','C4']);p.add_argument('--worker',action='store_true')
    p.add_argument('--child');p.add_argument('--recover-child');p.add_argument('--number',type=int)
    p.add_argument('--proof');p.add_argument('--plan');p.add_argument('--output',type=Path);args=p.parse_args()
    if args.recover_child:return recovery_child(args.recover_child,args.plan,args.proof)
    if args.child:return worker(args.child,args.number,args.case,args.proof,args.plan)
    if args.worker:
        tracked=[p for p in TOOLS.rglob('*.py') if '__pycache__' not in p.parts]
        identity={str(p.relative_to(TOOLS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked}
        emit(event='scenario_start',scenario_id=args.case,case_ids=[args.case]);result=probe(args.case)
        unchanged=all(hashlib.sha256((TOOLS/p).read_bytes()).hexdigest()==sha for p,sha in identity.items())
        result['ok']=bool(result['ok'] and result['seconds']<=120 and unchanged)
        emit(event='shard_result',complete=True,ok=result['ok'],result=result,source_unchanged=unchanged,
             tools_source_sha256=engine.canonical_hash(identity));return 0 if result['ok'] else 2
    result=supervise_command(args.case,[sys.executable,'-B',__file__,'--case',args.case,'--worker'],120,
        cwd=TOOLS.parent.parent,heartbeat_seconds=10,progress_prefix='AOS19 ')
    result['classification']=classify(result)
    if args.output:args.output.write_text(json.dumps(result,indent=2))
    print(json.dumps({'case':args.case,'classification':result['classification']}));return 0 if result['classification']=='PASS' else 2


if __name__=='__main__':raise SystemExit(main())
