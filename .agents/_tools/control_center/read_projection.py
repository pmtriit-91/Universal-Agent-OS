"""Bounded presentation, never a substitute for Context source validation."""
from __future__ import annotations
import json
import re

MAX_RECORDS = 20
STATES = {'FRESH', 'STALE', 'DEGRADED', 'UNCONFIGURED', 'UNKNOWN'}
TOKEN = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}\Z')
SENSITIVE = re.compile(r'(password|credential|secret|api[_-]?key|access[_-]?token|bearer)', re.I)
HASH = re.compile(r'[a-f0-9]{40}(?:[a-f0-9]{24})?\Z')
ENUMS = {'tier': {'hot', 'warm', 'cold'},
         'kind': {'identity', 'current-state', 'guardrail', 'decision', 'research', 'historical', 'convention', 'known-issue'},
         'status': {'active', 'superseded', 'archived', 'claimed', 'in-progress', 'blocked', 'handoff', 'completed'}}


def token(value):
    return value if isinstance(value, str) and TOKEN.fullmatch(value) and not SENSITIVE.search(value) else None


def version(value):
    return value if isinstance(value, str) and HASH.fullmatch(value) else None


def reference(value):
    if not isinstance(value, dict) or not isinstance(value.get('path'), str):
        return None
    path = value['path']
    if (len(path) > 200 or not path.startswith(('docs/', 'project/', '.agents/project/'))
            or SENSITIVE.search(path) or any(p in ('', '.', '..') for p in path.split('/'))
            or not re.fullmatch(r'[A-Za-z0-9_./-]+', path)):
        return None
    return {'path': path, 'sha256': version(value.get('sha256')), 'git_commit': version(value.get('git_commit'))}


def record(item):
    if not isinstance(item, dict):
        return {'id': None, 'display_status': 'REDACTED'}
    result = {'id': token(item.get('id')), 'display_status': 'METADATA_ONLY'}
    for field, allowed in ENUMS.items():
        value = item.get(field)
        result[field] = value if isinstance(value, str) and value in allowed else 'UNKNOWN'
    result['owner'] = token(item.get('owner'))
    refs = item.get('source_refs')
    result['source_refs'] = [r for r in (reference(v) for v in refs[:4]) if r] if isinstance(refs, list) else []
    result['free_text_hidden'] = True
    return result


def memory_projection(snapshot):
    snapshot = snapshot if isinstance(snapshot, dict) else {}
    health = snapshot.get('health') if isinstance(snapshot.get('health'), dict) else {}
    context = snapshot.get('context') if isinstance(snapshot.get('context'), dict) else {}
    state = health.get('state')
    state = state if isinstance(state, str) and state in STATES else 'UNKNOWN'
    loaded_state = context.get('freshness_state')
    loaded_state = loaded_state if isinstance(loaded_state, str) and loaded_state in STATES else 'UNKNOWN'
    project_id, loaded_project = token(health.get('project_id')), token(context.get('project_id'))
    records = context.get('records') if isinstance(context.get('records'), list) else []
    tasks = context.get('tasks') if isinstance(context.get('tasks'), list) else []
    domains = [
        {'domain': 'context-health', 'state': state, 'project_id': project_id,
         'source_version': version(health.get('refreshed_commit')), 'authority_owner': 'ContextMemoryService'},
        {'domain': 'context-records', 'state': loaded_state, 'project_id': loaded_project,
         'source_version': version(context.get('source_version')), 'authority_owner': 'ContextMemoryService'},
    ]
    coherence = 'COHERENCE_UNVERIFIED'
    if project_id is None or loaded_project is None or state not in {'FRESH', 'STALE'} or loaded_state not in {'FRESH', 'STALE'}:
        coherence = 'INCOMPLETE'
    if project_id and loaded_project and project_id != loaded_project:
        coherence = 'MIXED'
    if state in {'FRESH', 'STALE'} and loaded_state in {'FRESH', 'STALE'} and state != loaded_state:
        coherence = 'MIXED'
    # Versions from different source identities are not automatically comparable.
    same_source = token(health.get('source_id')) == token(context.get('source_id')) is not None
    versions = [d['source_version'] for d in domains]
    if same_source and all(versions) and versions[0] != versions[1]:
        coherence = 'MIXED'
    usable = loaded_state in {'FRESH', 'STALE'} and project_id is not None and project_id == loaded_project
    shown_records = [record(v) for v in records[:MAX_RECORDS]] if usable else []
    shown_tasks = [record(v) for v in tasks[:MAX_RECORDS]] if usable else []
    action = 'INSPECT_CONTEXT_AUTHORITY' if usable else 'REESTABLISH_CONTEXT_AUTHORITY'
    if coherence == 'MIXED':
        action = 'REFRESH_AND_REVIEW_AGAIN'
    return bounded({
        'schema_version': 1, 'ok': usable and coherence != 'MIXED', 'project_id': project_id,
        'freshness': loaded_state, 'known': usable, 'coherence': coherence,
        'joint_state_established': False, 'domains': domains,
        'health': {'state': state, 'source_version': domains[0]['source_version']},
        'context': {'ok': usable, 'freshness_state': loaded_state,
                    'authoritative': usable and loaded_state == 'FRESH' and context.get('authoritative') is True,
                    'source_version': domains[1]['source_version'], 'records': shown_records, 'tasks': shown_tasks},
        'records': shown_records, 'tasks': shown_tasks,
        'visible_limit': MAX_RECORDS, 'records_omitted': max(0, len(records) - len(shown_records)),
        'tasks_omitted': max(0, len(tasks) - len(shown_tasks)),
        'process_liveness': 'UNKNOWN', 'status_basis': 'DURABLE_LAST_KNOWN',
        'next_safe_action': action, 'mutation_authority': False,
        'limitations': ['NO_JOINT_STATE_WITNESS', 'FREE_TEXT_HIDDEN', 'NO_PROCESS_LIVENESS_WITNESS'],
    })


def bounded(value):
    if len(json.dumps(value, ensure_ascii=False).encode()) > 65536:
        return {'ok': False, 'reason_codes': ['PROJECTION_LIMIT_EXCEEDED'], 'coherence': 'INCOMPLETE',
                'mutation_authority': False, 'next_safe_action': 'NARROW_READ_SCOPE'}
    return value
