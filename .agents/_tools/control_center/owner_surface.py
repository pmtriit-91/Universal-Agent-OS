"""Bounded, derived semantics shared by owner-facing clients."""
from __future__ import annotations

from control_center.observation import observe, ReadWindow, sha
from control_center.read_projection import bounded, token
from control_center.settings_review import FIELDS, digest, identity, read


def unsupported(code, next_safe_action):
    return bounded({'ok': False, 'supported': False, 'reason_codes': [code],
                    'next_safe_action': next_safe_action, 'mutation_authority': False})


def settings(service):
    """Expose only settings whose current consumers are proven by reviewed-settings code."""
    try:
        from agent_os_domain import validate_project_settings
        window = ReadWindow(service.root)
        binding = window.document('project/project-binding.json', {})
        project_id = token(binding.get('project_id'))
        document = window.document('project/skill-config.json', {})
        if not project_id or validate_project_settings(document, project_id):
            raise ValueError('invalid source authority')
        project = {'project_id': project_id, 'binding_sha256': digest(binding),
                   'root_fingerprint': digest(str(service.root))}
        values = []
        for field, (category, consequence) in FIELDS.items():
            group, key = field.split('.')
            value = document.get(group, {}).get(key)
            if type(value) is not int:
                raise ValueError('invalid supported setting')
            values.append({'field': field, 'value': value, 'category': category,
                           'consequence': consequence, 'control': 'REVIEW_REQUIRED'})
        overrides = document.get('capability_overrides', {})
        if not isinstance(overrides, dict) or len(overrides) > 18:
            raise ValueError('invalid overrides')
        registry = window.document('routing/capability-registry.json', {}) if overrides else {}
        descriptors = window.document('routing/capability-descriptors.json', {}) if overrides else {}
        for name, value in sorted(overrides.items()):
            active = {d.get('id') for d in descriptors.get('capabilities', []) if isinstance(d, dict) and d.get('lifecycle_state') == 'active'}
            if (not token(name) or name not in active or name not in {**registry.get('capabilities', {}), **registry.get('vendor_skills', {})}
                    or value not in {'automatic', 'manual-only', 'disabled'}):
                raise ValueError('invalid override')
            values.append({'field': f'capability_overrides.{name}', 'value': value,
                           'category': 'BEHAVIOR_PREFERENCE',
                           'consequence': 'CAPABILITY_SELECTION_FILTER_NOT_PERMISSION',
                           'control': 'REVIEW_REQUIRED'})
        dirty = service.git('status', '--porcelain')
        result = {'ok': True, 'project': project, 'coherence': 'COHERENCE_UNVERIFIED',
                  'freshness': 'OBSERVED', 'authority': 'TransactionService',
                  'review_gate': 'READY_FOR_SERVICE_REVALIDATION' if dirty == '' else 'DIRTY_OR_UNAVAILABLE_GIT',
                  'temporality': 'CURRENT_OBSERVATION', 'settings': values,
                  'locked_controls': [
                      {'field': 'automation.activation_requires_approval', 'value': True},
                      {'field': 'automation.background_daemon', 'value': False},
                      {'field': 'automation.auto_commit', 'value': False},
                      {'field': 'automation.auto_push', 'value': False}],
                  'supported_changes': sorted(FIELDS),
                  'source_refs': [{'path': 'project/skill-config.json',
                                   'sha256': sha(window.read('project/skill-config.json')), 'authority': 'PROJECT_POLICY'}],
                  'mutation_authority': False}
        if window.changed():
            return unsupported('SETTINGS_CHANGED_DURING_OBSERVATION', 'REFRESH_AND_REVIEW_AGAIN')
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
        ready = state.get('ok') and state.get('review_gate') == 'READY_FOR_SERVICE_REVALIDATION'
        return bounded({'ok': state.get('ok', False), 'topic': topic, 'project': state.get('project'),
                        'temporality': 'CURRENT_OBSERVATION', 'coherence': state.get('coherence', 'UNKNOWN'),
                        'verdict': 'REVIEW_ELIGIBLE_REVALIDATION_REQUIRED' if ready else 'BLOCKED_OR_DEGRADED',
                        'reason_codes': state.get('reason_codes', ['SUPPORTED_CONSUMERS_VERIFIED'] if ready else ['DIRTY_OR_UNAVAILABLE_GIT']),
                        'consequence': 'ONLY_LISTED_FIELDS_CAN_CREATE_A_REVIEW',
                        'gates': ['CLEAN_GIT', 'OWNING_SERVICE_CURRENTNESS', 'EXACT_REVIEW', 'CONFIRMATION'],
                        'affected_scope': ['project/skill-config.json'],
                        'next_safe_action': 'CREATE_EXACT_SETTINGS_REVIEW' if ready else 'REESTABLISH_SETTINGS_PRECONDITIONS',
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


def apply_settings(service, review, confirm):
    result = service.apply_reviewed_settings(review, confirm)
    if result.get('ok') or result.get('receipt'):
        receipt = service.reviewed_settings_result(review)
        return {**receipt, 'ok': result.get('ok', False), 'reason_codes': result.get('reason_codes', [])}
    return bounded(result)


def apply_recovery(service, review, confirm):
    result = service.recover_reviewed(review, confirm)
    # The service result may contain a raw acknowledged Context receipt; never publish it.
    return bounded({k: result[k] for k in ('ok', 'outcome', 'plan_id', 'transaction_id', 'reason_codes',
                                         'acknowledged_effect_preserved') if k in result} |
                   {'temporality': 'CURRENT_OPERATION_RESULT', 'mutation_authority': False})


def support_matrix():
    return {'ok': True, 'schema_version': 1, 'semantics': 'AOS20_OWNER_EXPERIENCE',
            'operations': {
                'orient': {'web': 'SUPPORTED', 'cli': 'SUPPORTED', 'mcp': 'SUPPORTED'},
                'explain': {'web': 'SUPPORTED', 'cli': 'SUPPORTED', 'mcp': 'SUPPORTED'},
                'reviewed-settings': {'web': 'SUPPORTED', 'cli': 'SUPPORTED', 'mcp': 'UNSUPPORTED_READ_ONLY_ADAPTER'},
                'reviewed-context-recovery': {'web': 'SUPPORTED', 'cli': 'SUPPORTED', 'mcp': 'UNSUPPORTED_READ_ONLY_ADAPTER'}},
            'limitations': ['LOCAL_REPOSITORY_EVIDENCE_ONLY', 'PROCESS_LIVENESS_UNKNOWN',
                            'MCP_OWNER_MUTATIONS_UNSUPPORTED'], 'mutation_authority': False}
