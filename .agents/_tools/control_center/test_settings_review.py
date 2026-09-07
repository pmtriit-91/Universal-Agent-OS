#!/usr/bin/env python3
"""Bounded review-to-effect acceptance for the settings transaction owner."""
from __future__ import annotations
import json, sys, tempfile
import shutil
from unittest.mock import patch
from copy import deepcopy
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent_os_transactions import TransactionService
from agent_os_capability_lifecycle import CapabilityLifecycleService
import agent_os_capabilities as capabilities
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
        assert CapabilityLifecycleService(agent).budget() == 2097152, 'actual assembly budget consumer differs'
        lookup = service.reviewed_settings_result(reviewed['review'])
        results.append(('historical-result-is-bounded', lookup.get('ok') is True and lookup.get('temporality') == 'HISTORICAL_RECEIPT' and 'desired' not in lookup))
        before = service.target.read_bytes()
        duplicate = service.apply_reviewed_settings(reviewed['review'], True)
        results.append(('duplicate-no-second-effect', duplicate.get('reason_codes') == ['PLAN_NOT_PENDING'] and before == service.target.read_bytes()))
        receipt_path = service.receipts / (applied['receipt']['transaction_id'] + '.json')
        receipt_path.unlink()
        missing = service.reviewed_settings_result(reviewed['review'])
        results.append(('lost-response-no-proof-no-replay', missing.get('reason_codes') == ['OUTCOME_UNKNOWN_DO_NOT_REPLAY'] and before == service.target.read_bytes()))

        root, agent = repository(Path(tmp), 'substitution')
        service = TransactionService(agent)
        r = service.plan_reviewed_settings({'budgets.plan_expiry_seconds': 120})['review']
        before = service.target.read_bytes()
        assert not service.apply_reviewed_settings(r, False)['ok'] and before == service.target.read_bytes()
        for field, wrong in [('transaction_domain', 'memory'), ('project', {}), ('plan_version', 'f' * 64), ('effects', [])]:
            replacement = deepcopy(r); replacement[field] = wrong
            rejected = service.apply_reviewed_settings(replacement, True)
            results.append((field + '-substitution-rejected', rejected.get('reason_codes') == ['REVIEW_MISMATCH'] and before == service.target.read_bytes()))
        cloned = Path(tmp) / 'cloned'
        shutil.copytree(root, cloned)
        other = TransactionService(cloned / '.agents')
        rejected = other.apply_reviewed_settings(r, True)
        results.append(('same-id-cloned-root-rejected', rejected.get('reason_codes') == ['REVIEW_MISMATCH'] and before == other.target.read_bytes()))

        root, agent = repository(Path(tmp), 'consumer')
        routing = agent / 'routing'; routing.mkdir()
        registry = {'capabilities': {'demo': {'triggers': ['demo']}}}
        descriptors = {'capabilities': [{'id': 'demo', 'lifecycle_state': 'active', 'summary': 'demo'}]}
        (routing / 'capability-registry.json').write_text(json.dumps(registry))
        (routing / 'capability-descriptors.json').write_text(json.dumps(descriptors))
        git(root, 'add', '.'); git(root, 'commit', '-qm', 'consumer fixture')
        service = TransactionService(agent)
        with patch.object(capabilities, 'PROJECT_SETTINGS_PATH', service.target), patch.object(capabilities, 'REGISTRY_PATH', routing / 'capability-registry.json'), patch.object(capabilities, 'DESCRIPTORS_PATH', routing / 'capability-descriptors.json'):
            old_selection = capabilities.route_capability('demo')
            r = service.plan_reviewed_settings({'capability_overrides.demo': 'disabled'})['review']
            result = service.apply_reviewed_settings(r, True)
            new_selection = capabilities.route_capability('demo')
            results.append(('actual-governed-consumer-effect', result.get('ok') and old_selection['selected']['id'] == 'demo' and {'id': 'demo', 'reason': 'project_override:disabled'} in new_selection['excluded']))
        git(root, 'add', '.'); git(root, 'commit', '-qm', 'record settings effect')
        r = service.plan_reviewed_settings({'capability_overrides.demo': 'manual-only'})['review']
        descriptors['capabilities'][0]['lifecycle_state'] = 'quarantined'
        (routing / 'capability-descriptors.json').write_text(json.dumps(descriptors))
        before = service.target.read_bytes()
        rejected = service.apply_reviewed_settings(r, True)
        quarantined_rejected = not rejected.get('ok') and before == service.target.read_bytes()
        descriptors['capabilities'][0]['lifecycle_state'] = 'active'
        (routing / 'capability-descriptors.json').write_text(json.dumps(descriptors))
        registry['capabilities']['demo']['triggers'] = ['different-intent']
        (routing / 'capability-registry.json').write_text(json.dumps(registry))
        rejected = service.apply_reviewed_settings(r, True)
        results.append(('consumer-state-drift-rejects-old-review', quarantined_rejected and rejected.get('reason_codes') == ['REVIEW_MISMATCH'] and before == service.target.read_bytes()))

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
