#!/usr/bin/env python3
"""Bounded review-to-effect acceptance for the settings transaction owner."""
from __future__ import annotations
import json, sys, tempfile
from copy import deepcopy
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent_os_transactions import TransactionService
from control_center.test_support import BASE_SETTINGS, git

def repository(parent: Path, name: str):
    root = parent / name
    agent = root / '.agents'
    (agent / 'project').mkdir(parents=True)
    (agent / 'skills' / 'project-memory').mkdir(parents=True)
    (agent / 'project' / 'project-binding.json').write_text(json.dumps({'project_id': 'fixture-project'}) + '\n')
    (agent / 'project' / 'skill-config.json').write_text(json.dumps(BASE_SETTINGS, indent=2) + '\n')
    (agent / 'skills' / 'project-memory' / 'SKILL.md').write_text('protected memory\n')
    (root / '.gitignore').write_text('.agents/_runtime/\n')
    (root / 'marker.txt').write_text('baseline\n')
    git(root, 'init', '-q'); git(root, 'config', 'user.name', 'Agent OS Test'); git(root, 'config', 'user.email', 'agent-os@example.invalid')
    git(root, 'add', '.'); git(root, 'commit', '-qm', 'fixture baseline')
    return root, agent

def main():
    results = []
    with tempfile.TemporaryDirectory(prefix='aos20-settings-review-') as tmp:
        root, agent = repository(Path(tmp), 'fixture')
        service = TransactionService(agent)
        changed = {'budgets.max_snapshot_bytes': 2097152}
        reviewed = service.plan_reviewed_settings(changed)
        results.append(('meaningful-allowlisted-effect', reviewed.get('ok') is True and reviewed['review']['effects'][0]['consequence'] == 'ASSEMBLY_SNAPSHOT_BYTE_LIMIT'))
        applied = service.apply_reviewed_settings(reviewed['review'], True)
        results.append(('effect-applied-through-owner', applied.get('ok') is True and json.loads((agent/'project/skill-config.json').read_text())['budgets']['max_snapshot_bytes'] == 2097152))
        results.append(('receipt-binds-review', applied.get('receipt', {}).get('review') == reviewed['review']))
        lookup = service.reviewed_settings_result(reviewed['review'])
        results.append(('historical-result-is-bounded', lookup.get('ok') is True and lookup.get('temporality') == 'HISTORICAL_RECEIPT' and 'desired' not in lookup))

        root, agent = repository(Path(tmp), 'stale')
        service = TransactionService(agent)
        review = service.plan_reviewed_settings({'budgets.plan_expiry_seconds': 120})['review']
        (agent/'project'/'skill-config.json').write_text(json.dumps({**BASE_SETTINGS, 'default_mode': 'FAST'}, indent=2) + '\n')
        rejected = service.apply_reviewed_settings(review, True)
        results.append(('changed-target-requires-new-review', 'REVIEW_STALE' in rejected.get('reason_codes', [])))

        root, agent = repository(Path(tmp), 'unsupported')
        service = TransactionService(agent)
        rejected = service.plan_reviewed_settings({'default_mode': 'FAST'})
        results.append(('unproven-consumer-unsupported', 'SETTING_CONSUMER_UNSUPPORTED' in rejected.get('reason_codes', []) or 'REVIEW_UNAVAILABLE_OR_UNSUPPORTED' in rejected.get('reason_codes', [])))
        rejected = service.plan_reviewed_settings({'automation.auto_push': True})
        results.append(('hard-safety-not-personalization', rejected.get('ok') is False))

    passed = sum(ok for _, ok in results)
    output = {'ok': passed == len(results), 'passed': passed, 'total': len(results), 'results': [{'id': i, 'passed': ok} for i, ok in results]}
    print(json.dumps(output, indent=2))
    raise SystemExit(0 if output['ok'] else 2)
if __name__ == '__main__': main()
