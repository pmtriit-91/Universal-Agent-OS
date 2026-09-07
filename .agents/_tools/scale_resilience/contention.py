"""Finite-arrival multiprocess progress through public submit_record, no test mutex."""
import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import time

TOOLS=Path(__file__).resolve().parents[1];sys.path.insert(0,str(TOOLS))
import agent_os_context_memory as engine
from context_crash import NOW
from continuity_portability.test_supervisor import supervise_command
from growth import classify,emit


def worker(root,number,gate):
    s=engine.ContextMemoryService(Path(root),now=NOW)
    support=runpy.run_path(str(TOOLS/'test-context-memory.py'))
    deadline=time.monotonic()+10
    while not Path(gate).exists():
        if time.monotonic()>deadline:return 2
        time.sleep(.01)
    outcomes=[]
    for i in range(4):
        identifier=f'worker-{number}-item-{i}'
        p=support['evidence_proposal'](identifier,'warm','decision','user-confirmed')
        result=s.submit_record(p,True,deadline_seconds=25,max_attempts=64)
        outcomes.append({'id':identifier,'ok':result.get('ok'),
                         'submission':result.get('submission'), 'reasons':result.get('reason_codes',[]),
                         'transaction_id':result.get('receipt',{}).get('transaction_id')})
    print(json.dumps(outcomes),flush=True)
    return 0 if all(r['ok'] for r in outcomes) else 2


def probe(count):
    support=runpy.run_path(str(TOOLS/'test-context-memory.py'))
    with tempfile.TemporaryDirectory(prefix='aos19-contend-') as temp:
        base=Path(temp);s=support['fixture'](base);support['initialize'](s)
        eligible=[f'worker-{w}-item-{i}' for w in range(count) for i in range(4)]
        gate=base/'start';started=time.monotonic()
        children=[subprocess.Popen([sys.executable,'-B',__file__,'--child',str(s.root),
            '--number',str(w),'--gate',str(gate)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for w in range(count)]
        gate.write_text('start')
        results=[]
        for child in children:
            output,error=child.communicate(timeout=max(1,115-(time.monotonic()-started)))
            if output:
                results.extend(json.loads(output))
            if child.returncode!=0 and not output:
                raise RuntimeError('child-no-result:'+error[:200])
        elapsed=time.monotonic()-started
        records=s.document(engine.WARM_REL,{})['records']
        counts={identifier:sum(r['id']==identifier for r in records) for identifier in eligible}
        ack=[r['transaction_id'] for r in results if r['ok']]
        ok=(len(results)==len(eligible) and set(r['id'] for r in results)==set(eligible)
            and all(r['ok'] and r['submission']['within_deadline'] for r in results)
            and all(v==1 for v in counts.values()) and len(set(ack))==len(eligible)
            and elapsed<=120 and s.doctor()['state']=='FRESH')
        return {'ok':ok,'eligible':eligible,'denominator':len(eligible),'effects':counts,
                'outcomes':results,'seconds':round(elapsed,4),'starved_or_failed':sum(not r['ok'] for r in results),
                'fairness_claim':'finite-arrival batch only; no perpetual-adversary scheduler guarantee'}


def main():
    p=argparse.ArgumentParser();p.add_argument('--workers',type=int,choices=(2,4),default=2)
    p.add_argument('--worker',action='store_true');p.add_argument('--child');p.add_argument('--number',type=int)
    p.add_argument('--gate');p.add_argument('--output',type=Path);args=p.parse_args()
    if args.child:return worker(args.child,args.number,args.gate)
    label=f'contention{args.workers}'
    if args.worker:
        emit(event='scenario_start',scenario_id=label,case_ids=[label])
        result=probe(args.workers);emit(event='shard_result',complete=True,ok=result['ok'],result=result)
        return 0 if result['ok'] else 2
    result=supervise_command(label,[sys.executable,'-B',__file__,'--workers',str(args.workers),'--worker'],
        120,cwd=TOOLS.parent.parent,heartbeat_seconds=10,progress_prefix='AOS19 ')
    result['classification']=classify(result)
    if args.output:args.output.write_text(json.dumps(result,indent=2))
    print(json.dumps({'classification':result['classification']}));return 0 if result['classification']=='PASS' else 2


if __name__=='__main__':raise SystemExit(main())
