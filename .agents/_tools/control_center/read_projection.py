"""Allowlisted, bounded owner-facing projections for Control Center reads."""
from __future__ import annotations
from typing import Any

MAX_TEXT = 240
MAX_RECORDS = 20

def _text(value: Any) -> str:
    value = str(value) if value is not None else ""
    return value[:MAX_TEXT]

def _ref(value: Any) -> dict[str, str] | None:
    if not isinstance(value, dict):
        return None
    path = value.get('path')
    if not isinstance(path, str) or not path.startswith(('docs/', 'project/', '.agents/project/')):
        return None
    return {'path': path[:200], 'sha256': _text(value.get('sha256'))} if isinstance(value.get('sha256'), str) else {'path': path[:200]}

def _record(item: Any) -> dict[str, Any] | None:
    if not isinstance(item, dict) or not isinstance(item.get('id'), str):
        return None
    result = {key: item[key] for key in ('id', 'tier', 'kind', 'status', 'owner') if key in item and isinstance(item[key], (str, int, bool))}
    if 'summary' in item:
        result['summary'] = _text(item['summary'])
    refs = [_ref(value) for value in item.get('source_refs', [])[:4]] if isinstance(item.get('source_refs'), list) else []
    result['source_refs'] = [value for value in refs if value is not None]
    return result

def memory_projection(snapshot: dict[str, Any]) -> dict[str, Any]:
    health = snapshot.get('health') if isinstance(snapshot.get('health'), dict) else {}
    context = snapshot.get('context') if isinstance(snapshot.get('context'), dict) else {}
    state = health.get('state') if health.get('state') in {'FRESH', 'STALE', 'DEGRADED', 'UNCONFIGURED'} else 'UNKNOWN'
    records = context.get('records') if isinstance(context.get('records'), list) else []
    tasks = context.get('tasks') if isinstance(context.get('tasks'), list) else []
    refs = [value for value in (_ref(item) for item in health.get('evidence_refs', [])) if value is not None]
    domains = [
        {'domain': 'context-health', 'state': state, 'source_version': _text(health.get('refreshed_commit') or health.get('git_head')), 'authority': 'project-context'},
        {'domain': 'context-records', 'state': 'FRESH' if context.get('ok') is True else 'UNKNOWN', 'source_version': _text(context.get('source_version')), 'authority': 'project-context'},
    ]
    source_versions = {item['source_version'] for item in domains if item['source_version']}
    coherence = 'COHERENCE_UNVERIFIED'
    if any(item['state'] in {'UNKNOWN', 'DEGRADED'} for item in domains):
        coherence = 'INCOMPLETE'
    elif len(source_versions) > 1:
        coherence = 'MIXED'
    next_action = 'Inspect current project context and task state.' if state in {'FRESH', 'STALE'} else 'Context is unavailable; re-establish project binding before control.'
    return {
        'ok': state in {'FRESH', 'STALE'}, 'project_id': _text(health.get('project_id')), 'authority': 'project-context',
        'health': {'state': state, 'source_version': _text(health.get('refreshed_commit') or health.get('git_head'))},
        'context': {'ok': context.get('ok') is True, 'source_version': _text(context.get('source_version'))},
        'freshness': state, 'known': state in {'FRESH', 'STALE'}, 'coherence': coherence,
        'domains': domains, 'records': [_record(item) for item in records[:MAX_RECORDS] if _record(item) is not None],
        'tasks': [_record(item) for item in tasks[:MAX_RECORDS] if _record(item) is not None],
        'handoff_count': snapshot.get('handoff_count') if isinstance(snapshot.get('handoff_count'), int) else 0,
        'process_liveness': 'UNKNOWN', 'evidence_refs': refs, 'next_safe_action': next_action,
        'mutation_authority': False, 'raw_conversation_stored': False,
    }
