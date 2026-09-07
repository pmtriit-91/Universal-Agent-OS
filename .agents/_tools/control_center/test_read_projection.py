#!/usr/bin/env python3
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from control_center.read_projection import memory_projection

def main():
    source = {'health': {'state': 'FRESH', 'project_id': 'fixture', 'git_head': 'abc', 'refreshed_commit': 'abc'}, 'context': {'ok': True, 'source_version': 'abc', 'records': [{'id': 'safe', 'summary': 'bounded', 'private': 'secret', 'source_refs': [{'path': 'https://private.example/token'}]}], 'tasks': [{'id': 't1', 'status': 'active'}]}, 'handoff_count': 2}
    result = memory_projection(source)
    checks = [
        result['coherence'] == 'COHERENCE_UNVERIFIED',
        result['process_liveness'] == 'UNKNOWN',
        result['mutation_authority'] is False,
        'private' not in json.dumps(result) and 'private.example' not in json.dumps(result),
        result['records'][0]['id'] == 'safe' and result['tasks'][0]['id'] == 't1',
    ]
    output = {'ok': all(checks), 'passed': sum(checks), 'total': len(checks)}
    print(json.dumps(output, indent=2)); raise SystemExit(0 if output['ok'] else 2)
if __name__ == '__main__': main()
