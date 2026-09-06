"""Actual abrupt-child Context apply probes; report gaps without relabeling them PASS."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import agent_os_context_memory as engine
from continuity_portability.test_supervisor import supervise_command

STAGES = ('first-write', 'all-writes', 'receipt', 'ack')
NOW = lambda: datetime(2026, 7, 19, 9, tzinfo=timezone.utc)


def emit(**value):
    print(json.dumps(value), flush=True)


def child(root, plan_id, stage):
    service = engine.ContextMemoryService(root, now=NOW)
    plan = json.loads((service.plans / f'{plan_id}.json').read_text())
    targets = {service.path(c['path']) for c in plan['changes']}
    count = 0
    original = engine.atomic_bytes
    def write(path, content):
        nonlocal count
        original(path, content)
        if path in targets:
            count += 1
            if stage == 'first-write' and count == 1:
                os._exit(73)
            if stage == 'all-writes' and count == len(targets):
                os._exit(73)
        if stage == 'receipt' and path.parent == service.receipts:
            os._exit(73)
    engine.atomic_bytes = write
    result = service.apply(plan_id, True)
    if stage == 'ack' and result.get('ok'):
        # Receipt identity observed by parent via explicit acknowledgement pipe.
        emit(event='ack', transaction_id=result['receipt']['transaction_id'])
        os._exit(73)
    emit(event='unexpected', result=result)
    return 2


def probe(stage):
    support = runpy.run_path(str(TOOLS / 'test-context-memory.py'))
    with tempfile.TemporaryDirectory(prefix='aos19-crash-') as temporary:
        service = support['fixture'](Path(temporary))
        support['initialize'](service)
        proposal = support['evidence_proposal']
        prior = service.plan_upsert(proposal('prior-ack', 'hot', 'guardrail', 'user-confirmed'))
        assert service.apply(prior['plan']['plan_id'], True)['ok']
        before_records = service.document(engine.HOT_REL, {})['records']
        planned = service.plan_upsert(proposal('new-work', 'hot', 'guardrail', 'user-confirmed'))
        assert planned['ok']
        plan = planned['plan']
        before_receipts = set(service.receipts.glob('*.json'))
        crashed = subprocess.run([sys.executable, '-B', __file__, '--child', str(service.root),
                                  '--plan', plan['plan_id'], '--stage', stage],
                                 capture_output=True, text=True, timeout=30)
        assert crashed.returncode == 73, crashed.stdout
        successor = engine.ContextMemoryService(service.root, now=NOW)
        health = successor.doctor()
        current_records = successor.document(engine.HOT_REL, {})['records']
        prior_preserved = all(r in current_records for r in before_records)
        new_count = sum(r['id'] == 'new-work' for r in current_records)
        replay = successor.apply(plan['plan_id'], True)
        receipts = set(service.receipts.glob('*.json')) - before_receipts
        has_recovery = hasattr(successor, 'recover') or hasattr(successor, 'plan_recovery')
        ack_seen = '"event": "ack"' in crashed.stdout
        states = []
        for change in plan['changes']:
            content = successor.read_bytes(change['path'])
            digest = hashlib.sha256(content).hexdigest() if content is not None else None
            states.append('after' if digest == change['after_sha256'] else 'before' if digest == change['before_sha256'] else 'other')
        return {'stage': stage, 'child_exit': crashed.returncode, 'ack_seen': ack_seen,
                'health': health['state'], 'prior_ack_preserved': prior_preserved,
                'new_effect_count': new_count, 'new_receipts': len(receipts),
                'target_states': states, 'replay_ok': replay.get('ok'),
                'replay_reason_codes': replay.get('reason_codes', []),
                'public_context_recovery_available': has_recovery,
                'contract_satisfied': prior_preserved and (stage == 'ack' and new_count == 1 and len(receipts) == 1),
                'scope': 'actual Context service, process exit; no power-loss or compound-load claim'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--stage', choices=STAGES, required=True)
    parser.add_argument('--child', type=Path)
    parser.add_argument('--plan')
    parser.add_argument('--worker', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.child:
        return child(args.child, args.plan, args.stage)
    if args.worker:
        emit(event='scenario_start', scenario_id=args.stage, case_ids=[args.stage])
        result = probe(args.stage)
        emit(event='shard_result', complete=True, ok=True, observation=result,
             meaning='probe completed; contract_satisfied is separate from harness success')
        return 0
    result = supervise_command(args.stage, [sys.executable, '-B', __file__, '--stage', args.stage, '--worker'],
                               120, cwd=TOOLS.parent.parent, heartbeat_seconds=10, progress_prefix='AOS19 ')
    if args.output:
        args.output.write_text(json.dumps(result, indent=2))
    print(json.dumps(result))
    return 0 if result['return_code'] == 0 and not result['protocol_errors'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
