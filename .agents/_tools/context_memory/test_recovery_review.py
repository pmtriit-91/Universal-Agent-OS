#!/usr/bin/env python3
"""Recovery review binds the exact Context journal state and outcome."""
from __future__ import annotations
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent_os_context_memory import ContextMemoryService
from context_memory import recovery
import runpy
SUPPORT = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'test-context-memory.py'))
RECOVERY_TEST = runpy.run_path(str(Path(__file__).resolve().parent / 'test_recovery.py'))

def main():
    checks = []
    with tempfile.TemporaryDirectory(prefix='aos20-recovery-review-') as tmp:
        service, plan = RECOVERY_TEST['setup'](Path(tmp), 'first-write')
        checks.append(('pending-after-interruption', recovery.pending(service)))
        reviewed = service.review_recovery(plan['plan_id'])
        checks.append(('review-binds-target', bool(reviewed.get('ok') and reviewed['review']['expected_outcome'] == 'rolled-back' and reviewed['review']['target_state'])))
        drift = service.path(plan['changes'][0]['path'])
        drift.write_bytes(drift.read_bytes() + b'drift')
        rejected = service.recover_reviewed(reviewed['review'], True)
        checks.append(('target-drift-requires-new-review', rejected.get('reason_codes') in (['RECOVERY_REVIEW_STALE'], ['RECOVERY_REVIEW_UNAVAILABLE'], ['CONTEXT_RECOVERY_CONFLICT_OR_INCOMPLETE']) and recovery.pending(service)))
        service2, plan2 = RECOVERY_TEST['setup'](Path(tmp) / 'second', 'receipt')
        reviewed2 = service2.review_recovery(plan2['plan_id'])
        result2 = service2.recover_reviewed(reviewed2.get('review', {}), True)
        checks.append(('reviewed-recovery-preserves-receipt', bool(reviewed2.get('ok') and result2.get('ok') and result2.get('outcome') == 'finalized' and not recovery.pending(service2))))
    passed = sum(bool(v) for _, v in checks)
    output = {'ok': passed == len(checks), 'passed': passed, 'total': len(checks), 'results': [{'id': k, 'passed': v} for k, v in checks]}
    print(json.dumps(output, indent=2))
    raise SystemExit(0 if output['ok'] else 2)
if __name__ == '__main__': main()
