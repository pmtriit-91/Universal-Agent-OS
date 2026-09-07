"""Real-service at/over-limit Context and immutable task-history probes."""
from __future__ import annotations
import argparse
from copy import deepcopy
import json
import hashlib
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import time

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import agent_os_context_memory as engine
from context_memory import task_ledger
from continuity_portability.test_supervisor import supervise_command
from growth import classify, emit

CASES = ['hot', 'warm', 'cold', 'projection', 'history32', 'history512', 'history4096', 'history4097']


def initialize(path):
    support = runpy.run_path(str(TOOLS/'test-context-memory.py'))
    service = support['fixture'](path)
    support['initialize'](service)
    return service


def install(service, stores, ledger, extra=None):
    desired = service.desired_with_manifest(stores, ledger, extra=extra)
    for relative, content in desired.items():
        path = service.path(relative)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)


def record(service, identifier, tier, summary='abc', status='superseded'):
    refs, errors = service.evidence_refs(['README.md'])
    assert not errors
    return {'schema_version':1,'id':identifier,'project_id':'fixture-project','tier':tier,
            'kind':{'hot':'guardrail','warm':'decision','cold':'historical'}[tier],
            'title':'Bounded record','summary':summary,'status':status,'authority':'user-confirmed',
            'source_refs':refs,'created_at':'2026-07-19T09:00:00Z','updated_at':'2026-07-19T09:00:00Z',
            'supersedes':[],'tags':[]}


def bounds(service, label):
    stores = service.current_stores()
    ledger = service.document(engine.TASKS_REL, {})
    if label in ('hot','warm'):
        limit = 32768 if label == 'hot' else 131072
        template = record(service,'bounded',label)
        records = stores[label]['records']
        while len(engine.json_bytes({'records':records})) < limit - 4500:
            item=deepcopy(template);item['id']=f'bounded-{len(records):04d}'
            item['summary']='x'*3000;records.append(item)
        item=deepcopy(template);item['id']='last';records.append(item)
        padding=limit-len(engine.json_bytes({'records':records}))
        assert 0 <= padding <= 3997
        item['summary'] += 'x'*padding
        assert len(engine.json_bytes({'records':records})) == limit
        install(service,stores,ledger)
        at=service.load('hot')
        item['summary']+='x'
        install(service,stores,ledger)
        over=service.load('hot')
        return {'at':at.get('freshness_state'),'over':over.get('health',{}).get('reason_codes',[]),
                'limit':limit,'ok':at.get('authoritative') is True and not over['ok']
                and 'CONTEXT_TIER_BUDGET_EXCEEDED' in over['health']['reason_codes']}
    if label == 'cold':
        template=record(service,'cold','cold')
        stores['cold']['records']=[dict(deepcopy(template),id=f'cold-{i:05d}') for i in range(5000)]
        install(service,stores,ledger);at=service.load('hot')
        stores['cold']['records'].append(dict(deepcopy(template),id='cold-over'))
        install(service,stores,ledger);over=service.load('hot')
        return {'at':at.get('freshness_state'),'over':over.get('health',{}).get('reason_codes',[]),
                'limit':5000,'ok':at.get('authoritative') is True and not over['ok']
                and 'CONTEXT_TIER_BUDGET_EXCEEDED' in over['health']['reason_codes']}
    template=record(service,'projection','warm',status='active')
    records=stores['warm']['records']
    for i in range(5):
        records.append(dict(deepcopy(template),id=f'projection-{i}',summary='x'*2500))
    content=service.render_projection('fixture-project',stores,ledger,65536)
    padding=16384-len(content)
    for item in records:
        amount=min(padding,4000-len(item['summary']))
        item['summary']+='x'*amount;padding-=amount
    assert padding==0
    assert len(records[-1]['summary']) <= 4000
    install(service,stores,ledger);at=service.load('hot')
    assert len(service.read_bytes(engine.PROJECTION_REL)) == 16384
    records[-1]['summary']+='x'
    try:
        service.desired_with_manifest(stores,ledger)
        rejected=False
    except ValueError:
        rejected=True
    return {'at':at.get('freshness_state'),'over_rejected':rejected,'limit':16384,
            'ok':at.get('authoritative') is True and rejected}


def history(service, count):
    entries=[];extra={};head=service.head()
    for i in range(count):
        identifier=f'segment-{i:08d}'
        predecessor=f'segment-{i-1:08d}' if i else None
        successor=f'segment-{i+1:08d}' if i+1<count else None
        task={'id':f'terminal-{i:05d}','title':'Completed work','owner':'fixture',
              'scope':['README.md'],'base_commit':head,'status':'complete',
              'claimed_at':'2026-07-19T09:00:00Z','updated_at':'2026-07-19T09:00:00Z','evidence':[]}
        segment={'schema_version':2,'project_id':'fixture-project','segment_id':identifier,
                 'sequence':i,'records':[task],'predecessor':predecessor,'successor':successor}
        content=engine.json_bytes(segment)
        extra[f'{task_ledger.V2_SEGMENTS_REL}/{identifier}.json']=content
        entries.append({'segment_id':identifier,'sequence':i,'record_count':1,'byte_count':len(content),
                        'sha256':engine.sha256_bytes(content),'project_id':'fixture-project',
                        'predecessor':predecessor,'successor':successor})
    index={'schema_version':2,'project_id':'fixture-project','active_facade':'active-tasks.json',
           'history_policy':'explicit-only','segment_record_limit':256,'segment_byte_limit':65536,'entries':entries}
    raw=engine.json_bytes(index);extra[task_ledger.V2_INDEX_REL]=raw
    ledger={'schema_version':2,'project_id':'fixture-project','tasks':[],
            'index':{'schema_version':2,'path':'task-ledger/index.json','sha256':engine.sha256_bytes(raw)}}
    install(service,service.current_stores(),ledger,extra)
    original=service.read_bytes;reads=[]
    def read(relative):
        reads.append(relative);return original(relative)
    service.read_bytes=read
    started=time.monotonic();current=service.load('hot');load_seconds=time.monotonic()-started
    current_segment_reads=sum(p.startswith(task_ledger.V2_SEGMENTS_REL+'/') for p in reads)
    started=time.monotonic();records,errors=task_ledger.v2_history(service,ledger);audit_seconds=time.monotonic()-started
    if count > 4096:
        return {'count':count,'ok':not current['ok'] and not records
                and any(e['code']=='TASK_LEDGER_V2_INDEX_ENTRIES_INVALID' for e in errors),
                'reasons':[e['code'] for e in errors], 'current_segment_reads':current_segment_reads}
    target=service.path(next(p for p in extra if p.startswith(task_ledger.V2_SEGMENTS_REL+'/')))
    before=target.read_bytes();target.write_bytes(before+b'x')
    corrupt_records,corrupt_errors=task_ledger.v2_history(service,ledger)
    # Exact before-image restoration is fixture repair, not production recovery proof.
    target.write_bytes(before);restored,restored_errors=task_ledger.v2_history(service,ledger)
    append=None
    if count == 4096:
        candidate=dict(task,id='terminal-over-bound')
        append=task_ledger.build_v2_terminal_append(service,ledger,candidate)
    ok=(current.get('authoritative') is True and current_segment_reads==0 and not errors
        and len(records)==count and not corrupt_records and bool(corrupt_errors)
        and len(restored)==count and not restored_errors and load_seconds<=10 and audit_seconds<=60
        and (append is None or append.get('reason_codes')==['TASK_LEDGER_V2_SEGMENT_LIMIT']))
    return {'count':count,'ok':ok,'current_segment_reads':current_segment_reads,
            'load_seconds':round(load_seconds,4),'audit_seconds':round(audit_seconds,4),
            'validated_records':len(records),'corruption_reasons':[e['code'] for e in corrupt_errors],
            'restored_records':len(restored),'repair_claim':'fixture-only; C4 production recovery still required'}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--case',choices=CASES,required=True)
    parser.add_argument('--worker',action='store_true');parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    if args.worker:
        emit(event='scenario_start',scenario_id=args.case,case_ids=[args.case])
        paths=[Path(__file__), TOOLS/'agent_os_context_memory.py',TOOLS/'context_memory/task_ledger.py']
        hashes={str(p.relative_to(TOOLS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
        with tempfile.TemporaryDirectory(prefix='aos19-boundary-') as temp:
            service=initialize(Path(temp))
            result=history(service,int(args.case[7:])) if args.case.startswith('history') else bounds(service,args.case)
            unchanged=all(hashes[str(p.relative_to(TOOLS))]==hashlib.sha256(p.read_bytes()).hexdigest() for p in paths)
            result['ok']=result['ok'] and unchanged
            emit(event='shard_result',complete=True,ok=result['ok'],evidence_complete=unchanged,
                 source_hashes=hashes,case=args.case,result=result)
        return 0 if result['ok'] else 2
    result=supervise_command(args.case,[sys.executable,'-B',__file__,'--case',args.case,'--worker'],
                             120,cwd=TOOLS.parent.parent,heartbeat_seconds=10,progress_prefix='AOS19 ')
    result['classification']=classify(result)
    if args.output:args.output.write_text(json.dumps(result,indent=2))
    print(json.dumps({'case':args.case,'classification':result['classification']}))
    return 0 if result['classification']=='PASS' else 2


if __name__=='__main__':raise SystemExit(main())
