"""Bounded real-service growth probes; fixture state is disposable, never authority."""
from __future__ import annotations
import argparse
from copy import deepcopy
import json
import hashlib
import os
from pathlib import Path
import platform
import runpy
import subprocess
import sys
import tempfile
import time

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
from agent_os_context_memory import ContextMemoryService, MANIFEST_REL, TASKS_REL, json_bytes
from continuity_portability.test_supervisor import supervise_command
from resources import Resources

WORKLOADS = {'small': (20, 1, 1, 2000), 'medium': (200, 8, 32, 2000),
             'large': (2000, 1, 128, 10000), 'fanout': (2000, 8, 128, 10000)}


def classify(result):
    if result.get('timed_out') or result.get('protocol_errors') or not result.get('streams_closed'):
        return 'TIMEOUT_OR_INCOMPLETE_EVIDENCE'
    worker = result.get('worker_result')
    if not isinstance(worker, dict) or worker.get('complete') is not True:
        return 'TIMEOUT_OR_INCOMPLETE_EVIDENCE'
    if worker.get('evidence_complete') is False:
        return 'TIMEOUT_OR_INCOMPLETE_EVIDENCE'
    if worker.get('infrastructure_failure') is True:
        return 'INFRASTRUCTURE_FAILURE'
    if result.get('return_code') == 0 and worker.get('ok') is True:
        return 'PASS'
    return 'PRODUCT_FAILURE'


def emit(**value):
    print(json.dumps(value, ensure_ascii=False), flush=True)


def fixture(base, spec):
    support = runpy.run_path(str(TOOLS / 'test-context-memory.py'))
    service = support['fixture'](base)
    support['initialize'](service)
    count, fanout, depth, files = spec
    project = service.project_root
    hooks = project/'.git/benchmark-empty-hooks'
    hooks.mkdir()
    subprocess.run(['git', 'config', 'core.hooksPath', str(hooks)], cwd=project, check=True)
    data = project / 'data'
    data.mkdir()
    for index in range(files):
        (data / f'f{index:05d}.txt').write_text(f'{index}\n')
    subprocess.run(['git', 'add', '.'], cwd=project, check=True, capture_output=True)
    subprocess.run(['git', 'commit', '-qm', 'synthetic files'], cwd=project, check=True)
    for index in range(depth - 1):
        subprocess.run(['git', 'commit', '--allow-empty', '-qm', f'history {index}'], cwd=project, check=True)
    refs, errors = service.evidence_refs([f'data/f{i:05d}.txt' for i in range(fanout)])
    assert not errors
    stores = service.current_stores()
    for index in range(count):
        # Keep projection small independently of historical cardinality.
        tier = 'hot' if index < 4 else 'warm' if index < 10 else 'cold'
        stores[tier]['records'].append({
            'schema_version': 1, 'id': f'record-{index:05d}', 'project_id': 'fixture-project',
            'tier': tier, 'kind': {'hot': 'guardrail', 'warm': 'decision', 'cold': 'historical'}[tier],
            'title': f'Record {index}', 'summary': 'Verified synthetic evidence.', 'status': 'active',
            'authority': 'user-confirmed', 'source_refs': deepcopy(refs),
            'created_at': '2026-07-19T09:00:00Z', 'updated_at': '2026-07-19T09:00:00Z',
            'supersedes': [], 'tags': ['fixture']})
    desired = service.desired_with_manifest(stores, service.document(TASKS_REL, {}))
    for relative, content in desired.items():
        target = service.path(relative)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    subprocess.run(['git', 'add', '.'], cwd=project, check=True, capture_output=True)
    subprocess.run(['git', 'commit', '-qm', 'synthetic context'], cwd=project, check=True)
    return service


def valid_result(operation, result):
    if operation == 'load':
        return result.get('ok') is True and result.get('authoritative') is True and result.get('freshness_state') == 'FRESH'
    return result.get('ok') is True and result.get('state') == 'FRESH'


def accepted(measurement):
    resources = measurement['resources']
    return (measurement['valid'] and resources.get('complete') is True
            and measurement['seconds'] <= (10 if measurement['operation'] == 'load' else 60)
            and measurement['output_bytes'] <= 65536
            and resources.get('rss_upper_bound_bytes', 2**63) <= 512 * 1024 * 1024)


def measure(service, operation):
    counts = {'source_reads': 0, 'source_bytes': 0}
    original_read = service.read_bytes
    def read(relative):
        result = original_read(relative)
        counts['source_reads'] += 1
        counts['source_bytes'] += len(result or b'')
        return result
    service.read_bytes = read
    started = time.monotonic()
    try:
        with Resources() as resources:
            result = service.load('hot') if operation == 'load' else service.doctor()
        ok = valid_result(operation, result)
        detail = {'state': result.get('freshness_state', result.get('state')),
                  'reason_codes': result.get('reason_codes', [])[:3]}
        duration = time.monotonic() - started
        encoded_bytes = len(json.dumps(result).encode())
    finally:
        service.read_bytes = original_read
    return {'operation': operation, 'seconds': round(duration, 4), 'valid': ok,
            'output_bytes': encoded_bytes, 'resources': resources.result(),
            'io_scope': 'service.read_bytes logical reads; separate from resource filesystem counters', **counts, **detail}


def source_identity():
    paths = ['_tools/scale_resilience/growth.py', '_tools/scale_resilience/resources.py',
             '_tools/agent_os_context_memory.py', '_tools/context_memory/current_batch.py',
             '_tools/context_memory/evidence.py', '_tools/context_memory/git_batch.py',
             '_tools/context_memory/health.py', '_manifest/base-release-manifest.json']
    return {p: hashlib.sha256((TOOLS.parent/p).read_bytes()).hexdigest() for p in paths}


def worker(label):
    emit(event='scenario_start', scenario_id=label, case_ids=[label])
    identity = source_identity()
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix='aos19-growth-') as temporary:
        service = fixture(Path(temporary), WORKLOADS[label])
        baseline = service.validate_manifest(service.document(MANIFEST_REL, {}),
                                             verify_evidence=False, verify_handoffs=False)
        assert not (baseline['errors'] or baseline['stale'] or baseline['conflicts'])
        setup = time.monotonic() - started
        results = []
        for operation in ('load', 'doctor', 'load'):
            result = measure(service, operation)
            results.append(result)
            emit(event='measurement', workload=label, result=result)
        current = identity == source_identity()
        ok = current and all(accepted(r) for r in results)
        emit(event='shard_result', complete=True, ok=ok, workload=label,
             evidence_complete=current and all(r['resources']['complete'] for r in results),
             setup_seconds=round(setup, 3), spec=WORKLOADS[label], results=results,
             source_head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=TOOLS.parent.parent, text=True).strip(),
             source_hashes=identity, source_unchanged=current,
             environment={'system': platform.system(), 'machine': platform.machine(), 'python': platform.python_version()},
             claims={'os_page_cache_cold': False, 'p95': False,
                     'process_topology': 'synthetic worker and direct Git children; no hooks or attribute filters',
                     'token_count': 'UNKNOWN'})
    return 0 if ok else 2


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', choices=WORKLOADS, required=True)
    parser.add_argument('--worker', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.worker:
        return worker(args.case)
    result = supervise_command(args.case, [sys.executable, '-B', __file__, '--case', args.case, '--worker'],
                               120, cwd=TOOLS.parent.parent, heartbeat_seconds=10, progress_prefix='AOS19 ')
    result['classification'] = classify(result)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2))
    print(json.dumps({'classification': result['classification'], 'seconds': result['duration_seconds']}))
    return 0 if result['classification'] == 'PASS' else 2


if __name__ == '__main__':
    raise SystemExit(main())
