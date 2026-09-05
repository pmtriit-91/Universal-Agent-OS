"""Bounded memory-source diagnosis; usage and semantic harm remain unknown."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent_os_context_memory import ContextMemoryService
from governed_learning.inputs import EvidenceError, committed_bytes, git, read_subject, sha
from governed_learning.router_eval import unknown, DIMENSIONS


def records_of(store):
    if not isinstance(store, dict) or type(store.get('schema_version')) is not int:
        raise ValueError('invalid store')
    records = store.get('records')
    if not isinstance(records, list) or len(records) > 64:
        raise ValueError('unbounded records')
    if sum(len(record.get('source_refs', [])) for record in records) > 128:
        raise ValueError('unbounded refs')
    errors, records = ContextMemoryService().validate_store(
        store, store.get('tier'), store.get('project_id'), verify_evidence=False)
    if errors: raise ValueError('invalid records')
    return records


def diagnose(store, source_hashes=None):
    try:
        records = records_of(store)
        hashes = {} if source_hashes is None else source_hashes
        counts = {'current': 0, 'changed': 0, 'unknown': 0}
        seen = set()
        for record in records:
            if record['status'] != 'active': continue
            for ref in record['source_refs']:
                identity = (ref['path'], ref['sha256'], ref.get('git_commit'))
                if identity in seen: continue
                seen.add(identity)
                current = hashes.get(identity)
                counts['unknown' if current is None else 'current' if current == ref['sha256'] else 'changed'] += 1
        reasons = []
        if counts['changed']: reasons.append('MEMORY_SOURCE_HASH_MISMATCH')
        if counts['unknown']: reasons.append('MEMORY_SOURCE_NOT_VERIFIABLE')
        return {'ok': True, 'authority': 'advisory-only', 'subject_kind': 'memory',
                'record_count': len(records), 'unique_active_source_refs': len(seen),
                'source_states': counts, 'reason_codes': reasons,
                'dimensions': dict.fromkeys(DIMENSIONS, 'UNKNOWN'),
                'memory_usage': 'UNKNOWN', 'semantic_accuracy': 'UNKNOWN',
                'causal_identification': 'NOT IDENTIFIABLE', 'field_prevalence': 'UNKNOWN',
                'evidence_binding': 'UNVERIFIED_PROGRAMMATIC_INPUT'}
    except Exception:
        return unknown('MEMORY_CONTRACT_INVALID')


def run(root, relative, expected_hash):
    try:
        store, identity = read_subject(root, relative, expected_hash, 'memory')
        records = records_of(store)
        hashes = {}
        for record in records:
            if record['status'] != 'active': continue
            for ref in record['source_refs']:
                key = (ref['path'], ref['sha256'], ref.get('git_commit'))
                if key in hashes: continue
                hashes[key] = None
                path = ref['path']
                if not (path == 'README.md' or path.startswith(('docs/', '.agents/'))): continue
                if path.startswith(('.agents/_runtime/', '.agents/_telemetry/')): continue
                try:
                    data, head = committed_bytes(root, path)
                    if ref.get('git_commit') is None: continue
                    git(root, 'merge-base', '--is-ancestor', ref['git_commit'], head)
                    if head != identity['git_head']: return unknown('EVIDENCE_CHANGED')
                    hashes[key] = sha(data)
                except EvidenceError:
                    continue
        for key, value in hashes.items():
            if value is not None and sha(committed_bytes(root, key[0])[0]) != value:
                return unknown('EVIDENCE_CHANGED')
        # Recheck explicit subject: a concurrent update invalidates the snapshot.
        _, after = read_subject(root, relative, expected_hash, 'memory')
        if after != identity: return unknown('EVIDENCE_CHANGED')
        result = diagnose(store, hashes)
        if result['ok']: result.update(identity)
        return result
    except EvidenceError as error:
        return unknown(str(error))
    except Exception:
        return unknown('MEMORY_INPUT_UNAVAILABLE')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument('--subject', required=True)
    parser.add_argument('--sha256', required=True)
    args = parser.parse_args()
    result = run(args.root, args.subject, args.sha256)
    print(json.dumps(result, sort_keys=True, indent=2))
    raise SystemExit(0 if result['ok'] else 2)
