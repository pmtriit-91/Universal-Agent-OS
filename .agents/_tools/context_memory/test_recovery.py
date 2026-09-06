"""Real-process recovery, replay and authority counterexamples for Context apply."""
from datetime import datetime, timezone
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
from context_memory import recovery

SUPPORT = runpy.run_path(str(TOOLS / 'test-context-memory.py'))
CRASH = TOOLS / 'scale_resilience/context_crash.py'
NOW = lambda: datetime(2026, 7, 19, 9, tzinfo=timezone.utc)


def setup(base, stage='first-write'):
    s = SUPPORT['fixture'](base)
    SUPPORT['initialize'](s)
    p = s.plan_upsert(SUPPORT['evidence_proposal']('prior-ack', 'hot', 'guardrail', 'user-confirmed'))['plan']
    assert s.apply(p['plan_id'], True)['ok']
    p = s.plan_upsert(SUPPORT['evidence_proposal']('new-work', 'hot', 'guardrail', 'user-confirmed'))['plan']
    child = subprocess.run([sys.executable, '-B', str(CRASH), '--child', str(s.root), '--plan', p['plan_id'], '--stage', stage], capture_output=True, timeout=30)
    assert child.returncode == 73, child.stdout
    return s, p


def ids(s):
    return [r['id'] for r in s.document(engine.HOT_REL, {})['records']]


def recover_crash(root, plan_id):
    s = engine.ContextMemoryService(root, now=NOW)
    original = engine.atomic_bytes
    def write(path, content):
        original(path, content)
        if path == s.path(engine.HOT_REL):
            os._exit(74)
    engine.atomic_bytes = write
    s.recover(plan_id, True)
    return 2


def main():
    results = []
    def check(name, predicate):
        results.append({'id': name, 'passed': bool(predicate)})
    with tempfile.TemporaryDirectory(prefix='aos19-recovery-') as temporary:
        base = Path(temporary)
        for stage in ('first-write', 'all-writes', 'receipt'):
            s,p = setup(base/stage, stage)
            result = s.recover(p['plan_id'], True)
            expected = 'finalized' if stage == 'receipt' else 'rolled-back'
            check(stage, result.get('ok') and result['outcome'] == expected and 'prior-ack' in ids(s)
                  and ids(s).count('new-work') == int(stage == 'receipt') and not recovery.pending(s))
            check(stage+'-resume', s.doctor()['state']=='FRESH' and
                  not s.recover(p['plan_id'], True)['ok'] and ids(s).count('new-work') <= 1)
        s,p = setup(base/'ack', 'ack')
        check('ack-preserved', not recovery.pending(s) and ids(s).count('new-work')==1 and
              s.apply(p['plan_id'], True)['reason_codes']==['PLAN_NOT_PENDING'])
        s,p = setup(base/'guards')
        check('confirmation', s.recover(p['plan_id'], False)['reason_codes']==['WRITE_CONFIRMATION_REQUIRED'] and recovery.pending(s))
        check('competing-apply-blocked', s.apply(p['plan_id'], True)['reason_codes']==['CONTEXT_RECOVERY_REQUIRED'])
        check('foreign-plan', not s.recover('f'*24, True)['ok'] and recovery.pending(s))
        lock=s.acquire_lock()
        try:check('live-lock', 'TRANSACTION_LOCK_BUSY' in s.recover(p['plan_id'], True)['reason_codes'])
        finally:s.release_lock(lock)
        child=subprocess.run([sys.executable,'-B',__file__,'--recover-crash',str(s.root),p['plan_id']],capture_output=True,timeout=30)
        check('recovery-crash-replay', child.returncode==74 and s.recover(p['plan_id'],True).get('ok') and ids(s)==['prior-ack'])
        s,p=setup(base/'conflict')
        s.path(engine.HOT_REL).write_text('{"unowned":"mutation"}')
        check('byte-conflict', not s.recover(p['plan_id'],True)['ok'] and recovery.pending(s) and 'unowned' in s.path(engine.HOT_REL).read_text())
        s,p=setup(base/'head')
        subprocess.run(['git','commit','--allow-empty','-qm','foreign HEAD'],cwd=s.project_root,check=True)
        check('head-drift',not s.recover(p['plan_id'],True)['ok'] and recovery.pending(s))
        s,p=setup(base/'tamper')
        (s.runtime/recovery.JOURNAL).write_text('{}')
        check('journal-tamper',not s.recover(p['plan_id'],True)['ok'] and recovery.pending(s))
        s,p=setup(base/'receipt-conflict','receipt')
        j=json.loads((s.runtime/recovery.JOURNAL).read_text())
        (s.receipts/f"{j['transaction_id']}.json").write_text('{}')
        check('receipt-tamper',not s.recover(p['plan_id'],True)['ok'] and recovery.pending(s))
    print(json.dumps({'ok':all(r['passed'] for r in results),'total':len(results),'results':results},indent=2))
    return 0 if all(r['passed'] for r in results) else 2


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--recover-crash':
        raise SystemExit(recover_crash(Path(sys.argv[2]),sys.argv[3]))
    raise SystemExit(main())
