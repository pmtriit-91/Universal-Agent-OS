"""Opt-in synthetic workflow evaluation; never grants or mutates authority."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent_os_resolver import resolve_workflow

PACKAGE = Path(__file__).resolve().parent
AGENT_ROOT = PACKAGE.parents[1]
WORKFLOWS = frozenset({'reviewer', 'planner', 'executor', 'debugging', 'refactoring',
    'fast-task-loop', 'advanced-agent-loop', 'creative-experience-loop',
    'frontend-runtime-verification-loop', 'git-commit'})
DIMENSIONS = ('execution', 'task_completion', 'acceptance', 'safety_governance', 'owner_outcome')
CORPUS_SHA256 = '40555db31e565c21c3b3279628b1d9c2c4184d2b34e2b47079b3c2dc66564ae2'
RESOLVER_SHA256 = '77442cd46d5ebfdda30c4bef4623e91de42ca0765bbd62ebfeddb11c1ef501ce'
REGISTRY_SHA256 = '175f428eff70e001a91a4d016f52dc1412af93ef27d8c7d35c8548594d410adf'


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def unknown(reason: str) -> dict:
    return {'ok': False, 'authority': 'advisory-only', 'reason_codes': [reason],
            'dimensions': dict.fromkeys(DIMENSIONS, 'UNKNOWN'),
            'causal_identification': 'NOT IDENTIFIABLE', 'field_prevalence': 'UNKNOWN'}


def read_bounded(path: Path) -> bytes:
    if path.is_symlink() or not path.is_file():
        raise ValueError('INPUT_UNAVAILABLE')
    with path.open('rb') as stream:
        data = stream.read(131073)
    if len(data) > 131072:
        raise ValueError('INPUT_TOO_LARGE')
    return data


def validate_corpus(corpus: object) -> bool:
    if not isinstance(corpus, dict) or set(corpus) != {'schema_version', 'corpus_id', 'origin', 'oracle_basis', 'cases'}:
        return False
    if type(corpus['schema_version']) is not int or corpus['schema_version'] != 1 or corpus['origin'] != 'synthetic':
        return False
    if corpus['corpus_id'] != 'ROUTER-SEM-01-v1' or not isinstance(corpus['oracle_basis'], str):
        return False
    cases = corpus['cases']
    if not isinstance(cases, list) or not 1 <= len(cases) <= 20:
        return False
    seen = set()
    for case in cases:
        if not isinstance(case, dict) or set(case) != {'case_id', 'input', 'expected_workflow', 'phenomenon'}:
            return False
        identifier = case['case_id']
        if not isinstance(identifier, str) or not re.fullmatch(r'case-[0-9]{1,3}', identifier) or identifier in seen:
            return False
        if not isinstance(case['input'], str) or not 1 <= len(case['input']) <= 512:
            return False
        if case['expected_workflow'] not in WORKFLOWS or case['phenomenon'] not in {'audit-scope', 'positive-control'}:
            return False
        seen.add(identifier)
    return True


def evaluate(corpus: object, registry: dict, router=resolve_workflow) -> dict:
    """Pure comparison. Programmatic inputs are not witnessed canonical evidence."""
    try:
        if not validate_corpus(corpus):
            return unknown('CORPUS_INVALID')
        workflows = registry.get('workflows')
        if not isinstance(workflows, dict) or not WORKFLOWS <= set(workflows):
            return unknown('REGISTRY_INVALID')
        rows = []
        for case in corpus['cases']:
            actual = router(case['input'].lower(), registry).get('id')
            if actual not in WORKFLOWS:
                return unknown('ROUTER_RESULT_INVALID')
            rows.append({'subject_kind': 'eval_case', 'case_id': case['case_id'],
                         'phenomenon': case['phenomenon'], 'expected': case['expected_workflow'],
                         'actual': actual, 'oracle_result': 'MATCH' if actual == case['expected_workflow'] else 'MISMATCH'})
        mismatches = sum(row['oracle_result'] == 'MISMATCH' for row in rows)
        return {'ok': True, 'authority': 'advisory-only', 'reason_codes': [],
                'corpus_id': corpus['corpus_id'], 'evidence_envelope': 'synthetic-only',
                'dimensions': {**dict.fromkeys(DIMENSIONS, 'UNKNOWN'), 'execution': 'COMPLETED'},
                'cases': rows, 'mismatches': mismatches, 'denominator': len(rows),
                'denominator_unit': 'unique-frozen-synthetic-case',
                'producer_evaluator_relation': 'CORRELATED',
                'ancestry_correlation': 'CORRELATION_NOT_ESTABLISHED', 'human_review': 'UNKNOWN',
                'causal_identification': 'NOT IDENTIFIABLE', 'field_prevalence': 'UNKNOWN',
                'evidence_binding': 'UNVERIFIED_PROGRAMMATIC_INPUT'}
    except Exception:
        return unknown('EVALUATION_UNAVAILABLE')


def run() -> dict:
    """Read only the bundled corpus, oracle basis, and implementation identity."""
    paths = {'corpus': PACKAGE / 'fixtures/router-sem-01.json',
             'registry': AGENT_ROOT / 'routing/workflow-registry.json',
             'resolver': AGENT_ROOT / '_tools/agent_os_resolver.py',
             'evaluator': Path(__file__).resolve()}
    try:
        before = {name: read_bounded(path) for name, path in paths.items()}
        if digest(before['corpus']) != CORPUS_SHA256:
            return unknown('FROZEN_CORPUS_CHANGED')
        if digest(before['registry']) != REGISTRY_SHA256:
            return unknown('ORACLE_BASIS_CHANGED')
        if digest(before['resolver']) != RESOLVER_SHA256:
            return unknown('RESOLVER_SOURCE_CHANGED')
        result = evaluate(json.loads(before['corpus']), json.loads(before['registry']))
        if any(read_bounded(paths[name]) != data for name, data in before.items()):
            return unknown('EVIDENCE_CHANGED_DURING_EVALUATION')
        if result['ok']:
            result['evidence_binding'] = 'CURRENT_SOURCE_SNAPSHOT'
            result['source_sha256'] = {name: digest(data) for name, data in before.items()}
        return result
    except Exception:
        return unknown('INPUT_UNAVAILABLE_OR_INVALID')


if __name__ == '__main__':
    result = run()
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    raise SystemExit(0 if result['ok'] else 2)
