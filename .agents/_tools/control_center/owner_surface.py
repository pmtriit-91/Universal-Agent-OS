"""Bounded, derived semantics shared by owner-facing clients."""
from __future__ import annotations

from control_center.observation import observe
from control_center.read_projection import bounded
from control_center.settings_review import FIELDS, digest, identity, read


def unsupported(code, next_safe_action):
    return bounded({'ok': False, 'supported': False, 'reason_codes': [code],
                    'next_safe_action': next_safe_action, 'mutation_authority': False})


def settings(service):
    """Expose only settings whose current consumers are proven by reviewed-settings code."""
    try:
        project = identity(service)
        document = read(service.root, 'project/skill-config.json')
        values = []
        for field, (category, consequence) in FIELDS.items():
            group, key = field.split('.')
            value = document.get(group, {}).get(key)
            if type(value) is not int:
                raise ValueError('invalid supported setting')
            values.append({'field': field, 'value': value, 'category': category,
                           'consequence': consequence, 'control': 'REVIEW_REQUIRED'})
        overrides = document.get('capability_overrides', {})
        if not isinstance(overrides, dict) or len(overrides) > 100:
            raise ValueError('invalid overrides')
        for name, value in sorted(overrides.items()):
            if value not in {'automatic', 'manual-only', 'disabled'}:
                raise ValueError('invalid override')
            values.append({'field': f'capability_overrides.{name}', 'value': value,
                           'category': 'BEHAVIOR_PREFERENCE',
                           'consequence': 'CAPABILITY_SELECTION_FILTER_NOT_PERMISSION',
                           'control': 'REVIEW_REQUIRED'})
        result = {'ok': True, 'project': project, 'coherence': 'CURRENT_SOURCE',
                  'temporality': 'CURRENT_OBSERVATION', 'settings': values,
                  'locked_controls': [
                      {'field': 'automation.activation_requires_approval', 'value': True},
                      {'field': 'automation.background_daemon', 'value': False},
                      {'field': 'automation.auto_commit', 'value': False},
                      {'field': 'automation.auto_push', 'value': False}],
                  'supported_changes': sorted(FIELDS),
                  'source_refs': [{'path': 'project/skill-config.json',
                                   'sha256': digest(document), 'authority': 'PROJECT_POLICY'}],
                  'mutation_authority': False}
        return bounded(result)
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return unsupported('SETTINGS_OBSERVATION_UNAVAILABLE', 'INSPECT_PROJECT_SETTINGS_AUTHORITY')


def orient(memory_service):
    return observe(memory_service)


def explain(topic, memory_service, settings_service):
    """Explain one current action/block without leaking the underlying records."""
    if topic == 'context':
        state = orient(memory_service)
        return bounded({'ok': True, 'topic': topic, 'project': state.get('project'),
                        'temporality': 'CURRENT_OBSERVATION', 'coherence': state.get('coherence', 'UNKNOWN'),
                        'verdict': 'AVAILABLE' if state.get('ok') else 'BLOCKED_OR_DEGRADED',
                        'reason_codes': state.get('reason_codes', [f"CONTEXT_{state.get('freshness', 'UNKNOWN')}" ]),
                        'consequence': 'USE_ONLY_WITH_DISPLAYED_FRESHNESS_AND_COHERENCE',
                        'next_safe_action': state.get('next_safe_action'),
                        'source_refs': state.get('source_refs', []), 'mutation_authority': False})
    if topic == 'settings':
        state = settings(settings_service)
        return bounded({'ok': state.get('ok', False), 'topic': topic, 'project': state.get('project'),
                        'temporality': 'CURRENT_OBSERVATION', 'coherence': state.get('coherence', 'UNKNOWN'),
                        'verdict': 'REVIEW_AVAILABLE' if state.get('ok') else 'BLOCKED_OR_DEGRADED',
                        'reason_codes': state.get('reason_codes', ['SUPPORTED_CONSUMERS_VERIFIED']),
                        'consequence': 'ONLY_LISTED_FIELDS_CAN_CREATE_A_REVIEW',
                        'next_safe_action': 'CREATE_EXACT_SETTINGS_REVIEW' if state.get('ok') else state.get('next_safe_action'),
                        'source_refs': state.get('source_refs', []), 'mutation_authority': False})
    if topic == 'recovery':
        state = orient(memory_service)
        recovery = state.get('recovery', {'state': 'UNKNOWN'})
        return bounded({'ok': state.get('ok', False), 'topic': topic, 'project': state.get('project'),
                        'temporality': 'CURRENT_OBSERVATION', 'coherence': state.get('coherence', 'UNKNOWN'),
                        'verdict': recovery.get('state', 'UNKNOWN'),
                        'reason_codes': [f"RECOVERY_{recovery.get('state', 'UNKNOWN')}"] ,
                        'consequence': 'REVIEW_EXACT_TARGET_STATE_AND_EFFECT_BEFORE_CONFIRMATION',
                        'next_safe_action': state.get('next_safe_action'),
                        'source_refs': state.get('source_refs', []), 'mutation_authority': False})
    return unsupported('EXPLANATION_TOPIC_UNSUPPORTED', 'USE_CONTEXT_SETTINGS_OR_RECOVERY_TOPIC')


def support_matrix():
    return {'ok': True, 'schema_version': 1, 'semantics': 'AOS20_OWNER_EXPERIENCE',
            'operations': {
                'orient': {'web': 'SUPPORTED', 'cli': 'SUPPORTED', 'mcp': 'SUPPORTED'},
                'explain': {'web': 'SUPPORTED', 'cli': 'SUPPORTED', 'mcp': 'SUPPORTED'},
                'reviewed-settings': {'web': 'SUPPORTED', 'cli': 'SUPPORTED', 'mcp': 'UNSUPPORTED_READ_ONLY_ADAPTER'},
                'reviewed-context-recovery': {'web': 'SUPPORTED', 'cli': 'SUPPORTED', 'mcp': 'UNSUPPORTED_READ_ONLY_ADAPTER'}},
            'limitations': ['LOCAL_REPOSITORY_EVIDENCE_ONLY', 'PROCESS_LIVENESS_UNKNOWN',
                            'MCP_OWNER_MUTATIONS_UNSUPPORTED'], 'mutation_authority': False}
