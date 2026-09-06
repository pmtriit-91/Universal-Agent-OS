"""Bounded real-service growth probes; fixture state is disposable, never authority."""
from __future__ import annotations
import argparse
from copy import deepcopy
import json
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

WORKLOADS = {'small': (20, 1, 1, 2000), 'medium': (200, 8, 32, 2000),
             'large': (2000, 1, 128, 10000), 'fanout': (2000, 8, 128, 10000)}


def classify(result):
    if result.get('timed_out') or result.get('protocol_errors') or not result.get('streams_closed'):
        return 'TIMEOUT_OR_INCOMPLETE_EVIDENCE'
    worker = result.get('worker_result')
    if not isinstance(worker, dict) or worker.get('complete') is not True:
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


def measure(service, operation):
    counts = {'subprocesses': 0, 'source_reads': 0, 'source_bytes': 0}
    original_popen, original_read = subprocess.Popen, service.read_bytes
    def popen(*args, **kwargs):
        counts['subprocesses'] += 1
        return original_popen(*args, **kwargs)
    def read(relative):
        result = original_read(relative)
        counts['source_reads'] += 1
        counts['source_bytes'] += len(result or b'')
        return result
    subprocess.Popen, service.read_bytes = popen, read
    started = time.monotonic()
    try:
        if operation == 'load':
            result = service.load('hot')
            ok = result.get('ok') is True
            detail = {'state': result.get('health', {}).get('state')}
        else:
            result = service.validate_manifest(service.document(MANIFEST_REL, {}), verify_handoffs=False)
            ok = not (result['errors'] or result['stale'] or result['conflicts'])
            detail = {k: result[k][:3] for k in ('errors', 'stale', 'conflicts')}
        duration = time.monotonic() - started
        encoded_bytes = len(json.dumps(result).encode())
    finally:
        subprocess.Popen, service.read_bytes = original_popen, original_read
    try:
        import resource
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        rss_bytes = rss if sys.platform == 'darwin' else rss * 1024
    except ImportError:
        rss_bytes = None
    return {'operation': operation, 'seconds': round(duration, 4), 'valid': ok,
            'output_bytes': encoded_bytes, 'self_peak_rss_bytes': rss_bytes,
            'io_scope': 'service.read_bytes only; excludes Git internals', **counts, **detail}


def worker(label):
    emit(event='scenario_start', scenario_id=label, case_ids=[label])
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix='aos19-growth-') as temporary:
        service = fixture(Path(temporary), WORKLOADS[label])
        setup = time.monotonic() - started
        results = []
        for operation in ('load', 'validate', 'load'):
            result = measure(service, operation)
            results.append(result)
            emit(event='measurement', workload=label, result=result)
        ok = all(r['valid'] and r['seconds'] <= (10 if r['operation'] == 'load' else 60) for r in results)
        emit(event='shard_result', complete=True, ok=ok, workload=label,
             setup_seconds=round(setup, 3), spec=WORKLOADS[label], results=results,
             source_head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=TOOLS.parent.parent, text=True).strip(),
             environment={'system': platform.system(), 'machine': platform.machine(), 'python': platform.python_version()},
             claims={'os_page_cache_cold': False, 'p95': False, 'process_tree_rss': 'NOT_MEASURED'})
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
