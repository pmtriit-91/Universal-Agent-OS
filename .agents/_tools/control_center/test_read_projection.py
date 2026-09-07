#!/usr/bin/env python3
"""Projection counterexamples; observer integration has a separate evidence ceiling."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from control_center.read_projection import memory_projection, bounded


def fixture():
    return {'health': {'state': 'FRESH', 'project_id': 'fixture', 'refreshed_commit': 'a' * 40},
            'context': {'ok': True, 'freshness_state': 'FRESH', 'authoritative': True, 'project_id': 'fixture',
                        'records': [{'id': 'current-phase', 'kind': 'current-state', 'status': 'active'}],
                        'tasks': [{'id': 'task-one', 'owner': 'codex', 'status': 'in-progress'}]}}


def main():
    checks = []
    def check(name, condition):
        checks.append({'id': name, 'passed': bool(condition)})
    x = fixture(); r = memory_projection(x)
    check('all-fresh-without-witness', r['coherence'] == 'COHERENCE_UNVERIFIED' and not r['joint_state_established'])
    check('durable-not-process-liveness', r['process_liveness'] == 'UNKNOWN' and r['status_basis'] == 'DURABLE_LAST_KNOWN')
    check('metadata-and-legacy-nesting', r['context']['tasks'] == r['tasks'] and r['records'][0]['id'] == 'current-phase' and not r['mutation_authority'])
    x['context'].update(freshness_state='STALE', authoritative=False); r = memory_projection(x)
    check('ok-never-upgrades-stale', r['freshness'] == 'STALE' and not r['context']['authoritative'] and r['coherence'] == 'MIXED')
    x = fixture(); x['context'].pop('freshness_state'); r = memory_projection(x)
    check('missing-currentness-not-healthy', not r['ok'] and r['freshness'] == 'UNKNOWN' and r['coherence'] == 'INCOMPLETE')
    x = fixture(); x['context']['project_id'] = 'other-project'; r = memory_projection(x)
    check('foreign-project-not-displayed', r['coherence'] == 'MIXED' and not r['records'] and not r['ok'])
    x = fixture(); x['health']['source_id'] = x['context']['source_id'] = 'same-authority'
    x['context']['source_version'] = 'b' * 40; r = memory_projection(x)
    check('comparable-source-version-drift', r['coherence'] == 'MIXED')
    canary = 'password=fixture-sensitive-material'
    x = fixture(); x['context']['records'][0].update(summary=canary, title=canary, owner=canary,
        private=canary, source_refs=[{'path': 'docs/../secret.txt'}, {'path': 'docs/' + canary}])
    x['health']['reason_codes'] = [canary]; r = memory_projection(x)
    check('sensitive-fields-not-returned', canary not in json.dumps(r) and 'summary' not in r['records'][0] and not r['records'][0]['source_refs'])
    x = fixture(); x['context']['records'] *= 50; r = memory_projection(x)
    check('visible-bound-disclosed', len(r['records']) == 20 and r['records_omitted'] == 30 and len(json.dumps(r)) < 65536)
    x = fixture(); x['context']['records'] = [None, {'id': 'z' * 100000, 'status': []}]; r = memory_projection(x)
    check('malformed-and-oversize-metadata', len(json.dumps(r)) < 65536 and r['records'][1]['id'] is None)
    r = bounded({'raw': 'x' * 65537})
    check('response-budget-fails-closed', not r['ok'] and not r['mutation_authority'])
    print(json.dumps({'ok': all(c['passed'] for c in checks), 'total': len(checks), 'results': checks}, indent=2))
    return 0 if all(c['passed'] for c in checks) else 2


if __name__ == '__main__':
    raise SystemExit(main())
