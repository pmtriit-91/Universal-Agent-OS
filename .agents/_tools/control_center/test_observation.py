#!/usr/bin/env python3
"""Bounded observations with real Context authority fixtures and read races."""
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import agent_os_context_memory as engine
from control_center.observation import observe, ReadWindow, MAX_FILE
from context_memory.test_recovery import setup
from control_center.test_support import git
SUPPORT = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'test-context-memory.py'))


def main():
    checks = []
    def check(name, condition):
        checks.append({'id': name, 'passed': bool(condition)})
    with tempfile.TemporaryDirectory(prefix='aos20-observe-') as tmp:
        base = Path(tmp)
        s = SUPPORT['fixture'](base / 'healthy')
        (s.project_root / 'docs').mkdir(exist_ok=True)
        phase_source = s.project_root / 'docs' / 'phase.md'
        phase_source.write_text('Phase 42 opened, fixture authority.')
        git(s.project_root, 'add', 'docs/phase.md'); git(s.project_root, 'commit', '-qm', 'phase fixture')
        SUPPORT['initialize'](s)
        with patch.object(s, 'list_handoffs', side_effect=AssertionError('history scan')), patch.object(s, 'doctor', side_effect=AssertionError('full doctor')):
            r = observe(s)
        check('bounded-existing-authority', r['ok'] and r['coherence'] == 'COHERENCE_UNVERIFIED' and r['phase']['state'] == 'UNKNOWN' and r['elapsed_seconds'] < 10)
        p = SUPPORT['evidence_proposal']('current-phase', 'hot', 'current-state', 'project-decision')
        p['evidence'] = ['docs/phase.md']
        p['tags'] = ['phase-42', 'opened-active']; p['summary'] = 'password=synthetic-private-phase'
        plan = s.plan_upsert(p)['plan']; assert s.apply(plan['plan_id'], True)['ok']
        r = observe(s)
        check('project-declared-phase-no-private-prose', r['phase']['state'] == 'PROJECT_DECLARED' and 'phase-42' in r['phase']['labels'] and p['summary'] not in json.dumps(r))
        phase_source.write_text('changed evidence')
        r = observe(s)
        check('phase-evidence-stale-not-declared-current', r['phase']['state'] == 'UNKNOWN')
        with patch.object(ReadWindow, 'changed', return_value=True):
            r = observe(s)
        check('observed-change-mixed-no-authority', not r['ok'] and r['coherence'] == 'MIXED' and not r['mutation_authority'])
        s.path(engine.HOT_REL).write_text('x' * (MAX_FILE + 1))
        r = observe(s)
        check('oversize-source-bounded-failure', not r['ok'] and r['reason_codes'] == ['OBSERVATION_UNAVAILABLE_OR_LIMITED'])
        s.path(engine.HOT_REL).unlink(); s.path(engine.HOT_REL).symlink_to(s.project_root / 'README.md')
        check('symlink-source-rejected', not observe(s)['ok'])
        s.path(engine.HOT_REL).unlink(); os.mkfifo(s.path(engine.HOT_REL))
        r = observe(s)
        check('nonregular-source-no-block', not r['ok'] and r['elapsed_seconds'] < 1)
        interrupted, _ = setup(base / 'recovery')
        r = observe(interrupted)
        check('interrupted-condition-visible', r.get('recovery', {}).get('state') == 'REVIEW_REQUIRED' and not r['mutation_authority'])
        alien = interrupted.document(engine.TASKS_REL, {})
        alien['project_id'] = 'other-project'; interrupted.path(engine.TASKS_REL).write_text(json.dumps(alien))
        check('foreign-ledger-fails-closed', not observe(interrupted)['ok'])
    print(json.dumps({'ok': all(c['passed'] for c in checks), 'total': len(checks), 'results': checks}, indent=2))
    return 0 if all(c['passed'] for c in checks) else 2


if __name__ == '__main__':
    raise SystemExit(main())
