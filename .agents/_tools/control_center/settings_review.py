"""Derived settings reviews. Owning TransactionService holds the mutation lock."""
from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import re

LIMIT = 1024 * 1024
TOKEN = re.compile(r'^[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}$')
FIELDS = {
    'budgets.max_snapshot_bytes': ('PROJECT_POLICY', 'ASSEMBLY_SNAPSHOT_BYTE_LIMIT'),
    'budgets.plan_expiry_seconds': ('PROJECT_POLICY', 'SETTINGS_PLAN_LIFETIME_SECONDS'),
}


def read(root, relative):
    path = root / relative
    if not path.is_relative_to(root) or '..' in Path(relative).parts:
        raise ValueError('unsafe input')
    if any(p.is_symlink() for p in (path, *path.parents) if p.is_relative_to(root)):
        raise ValueError('unsafe input')
    if not path.is_file():
        raise ValueError('input is not a regular file')
    with path.open('rb') as stream:
        raw = stream.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError('oversized input')
    return json.loads(raw)


def failure(code):
    return {'ok': False, 'reason_codes': [code], 'mutation_authority': False}


def digest(value):
    from agent_os_transactions import canonical_hash
    return canonical_hash(value)


def identity(service):
    binding = read(service.root, 'project/project-binding.json')
    project = binding.get('project_id')
    if not isinstance(project, str) or not TOKEN.fullmatch(project):
        raise ValueError('project identity unavailable for review')
    return {'project_id': project, 'binding_sha256': digest(binding),
            'root_fingerprint': digest(str(service.root))}


def flatten(value, prefix=''):
    result = {}
    for key, item in value.items():
        path = f'{prefix}.{key}' if prefix else key
        if isinstance(item, dict):
            result.update(flatten(item, path))
        else:
            result[path] = item
    return result


def effects(service, before, after):
    old, new = flatten(before), flatten(after)
    changes = []
    for field in sorted(old.keys() | new.keys()):
        if old.get(field) == new.get(field):
            continue
        category, consequence = FIELDS.get(field, (None, None))
        if field.startswith('capability_overrides.'):
            identifier = field.removeprefix('capability_overrides.')
            registry = read(service.root, 'routing/capability-registry.json')
            if not TOKEN.fullmatch(identifier) or identifier not in {**registry.get('capabilities', {}), **registry.get('vendor_skills', {})}:
                raise ValueError('unsupported capability')
            descriptors = read(service.root, 'routing/capability-descriptors.json')
            if not any(d.get('id') == identifier and d.get('lifecycle_state') == 'active'
                       for d in descriptors.get('capabilities', []) if isinstance(d, dict)):
                raise ValueError('no active capability consumer')
            category, consequence = 'BEHAVIOR_PREFERENCE', 'CAPABILITY_SELECTION_FILTER_NOT_PERMISSION'
            if any(v not in (None, 'automatic', 'manual-only', 'disabled') for v in (old.get(field), new.get(field))):
                raise ValueError('unsupported value')
        elif field not in FIELDS or any(type(v) is not int for v in (old.get(field), new.get(field))):
            raise ValueError('unsupported effect')
        changes.append({'field': field, 'before': old.get(field), 'after': new.get(field),
                        'category': category, 'consequence': consequence})
    if not 1 <= len(changes) <= 20:
        raise ValueError('insufficient or oversized review')
    return changes


def build(service, plan_id):
    """Recompute from owning sources; caller must hold the existing service lock."""
    from agent_os_transactions import PLAN_ID, parse_time, sha256_bytes
    from agent_os_domain import validate_project_settings
    try:
        if not isinstance(plan_id, str) or not PLAN_ID.fullmatch(plan_id):
            return failure('PLAN_ID_INVALID')
        plan = read(service.root, f'_runtime/control-center/plans/{plan_id}.json')
        inputs = plan['input']
        if plan.get('status') != 'pending-approval':
            return failure('PLAN_NOT_PENDING')
        if plan.get('plan_id') != plan_id or digest(inputs)[:24] != plan_id:
            return failure('PLAN_INTEGRITY_FAILED')
        project = identity(service)
        before = read(service.root, 'project/skill-config.json')
        after = inputs['desired']
        if validate_project_settings(before, project['project_id']) or validate_project_settings(after, project['project_id']):
            return failure('SETTINGS_VALIDATION_FAILED')
        if (service.now() > parse_time(inputs['expires_at']) or service.git('rev-parse', 'HEAD') != inputs['git_head']
                or sha256_bytes(service.target.read_bytes()) != inputs['before_sha256']
                or service.protected_digest() != inputs['protected_digest']):
            return failure('REVIEW_STALE')
        code = {p: sha256_bytes((Path(__file__).resolve().parents[1] / p).read_bytes())
                for p in ('agent_os_transactions.py', 'control_center/settings_review.py', 'agent_os_domain.py',
                          'agent_os_capabilities.py', 'capability_lifecycle/shared.py', 'capability_lifecycle/candidate_validation.py')}
        consumer_sources = {}
        for relative in ('routing/capability-registry.json', 'routing/capability-descriptors.json',
                         'routing/capability-policy.json'):
            source = service.root / relative
            consumer_sources[relative] = digest(read(service.root, relative)) if source.exists() or source.is_symlink() else None
        value = {'schema_version': 1, 'project': project, 'transaction_domain': 'settings',
                 'operation': 'project-settings-update', 'plan_id': plan_id,
                 'plan_version': digest(plan), 'effect_sha256': inputs['after_sha256'],
                 'effects': effects(service, before, after), 'authority': 'TransactionService',
                 'preconditions': {'git_head': inputs['git_head'], 'before_sha256': inputs['before_sha256'],
                                   'protected_digest': inputs['protected_digest'], 'expires_at': inputs['expires_at'],
                                   'code_sha256': digest(code), 'consumer_sources_sha256': digest(consumer_sources)}, 'mutation_authority': False}
        value['review_sha256'] = digest(value)
        return {'ok': True, 'review': value}
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return failure('REVIEW_UNAVAILABLE_OR_UNSUPPORTED')


def review(service, plan_id):
    descriptor = service.acquire_lock()
    if descriptor is None:
        return failure('TRANSACTION_BUSY')
    try:
        return build(service, plan_id)
    finally:
        service.release_lock(descriptor)


def plan(service, changes):
    """Patch only reviewed consumer fields; persist only the existing owning plan."""
    try:
        if not isinstance(changes, dict) or not 1 <= len(changes) <= 20:
            return failure('REVIEW_UNAVAILABLE_OR_UNSUPPORTED')
        before = read(service.root, 'project/skill-config.json')
        desired = deepcopy(before)
        for field, value in changes.items():
            parts = field.split('.')
            if len(parts) != 2 or (field not in FIELDS and parts[0] != 'capability_overrides'):
                return failure('SETTING_CONSUMER_UNSUPPORTED')
            desired.setdefault(parts[0], {})[parts[1]] = value
        effects(service, before, desired)
        identity(service)
        result = service.plan_settings(desired)
        if not result.get('ok'):
            return {'ok': False, 'reason_codes': result.get('reason_codes', ['PLAN_UNAVAILABLE'])}
        return review(service, result['plan']['plan_id'])
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return failure('REVIEW_UNAVAILABLE_OR_UNSUPPORTED')


def applied_result(service, reviewed):
    """Lost-response lookup; never replay. Missing/unverifiable proof stays UNKNOWN."""
    try:
        if reviewed['project'] != identity(service) or reviewed['transaction_domain'] != 'settings':
            return failure('REVIEW_MISMATCH')
        from agent_os_transactions import PLAN_ID
        plan_id = reviewed['plan_id']
        if not PLAN_ID.fullmatch(plan_id):
            return failure('PLAN_ID_INVALID')
        plan = read(service.root, f'_runtime/control-center/plans/{plan_id}.json')
        txid = plan.get('transaction_id', '')
        if not PLAN_ID.fullmatch(txid):
            return failure('OUTCOME_UNKNOWN_DO_NOT_REPLAY')
        receipt = read(service.root, f'_runtime/control-center/receipts/{txid}.json')
        hashed = {k: v for k, v in receipt.items() if k != 'content_sha256'}
        if (receipt.get('content_sha256') != digest(hashed) or receipt.get('review') != reviewed
                or receipt.get('plan_id') != plan_id or receipt.get('transaction_id') != txid
                or receipt.get('status') not in {'applied', 'rolled-back'}
                or receipt.get('operation') != 'project-settings-update'
                or not re.fullmatch(r'[a-f0-9]{64}', str(receipt.get('after_sha256')))
                or not re.fullmatch(r'[a-f0-9]{40}(?:[a-f0-9]{24})?', str(receipt.get('git_head')))):
            return failure('OUTCOME_UNKNOWN_DO_NOT_REPLAY')
        return {'ok': True, 'temporality': 'HISTORICAL_RECEIPT', 'status': receipt['status'],
                'plan_id': plan_id, 'transaction_id': txid, 'project': reviewed['project'],
                'transaction_domain': 'settings', 'review_sha256': reviewed['review_sha256'],
                'effect_sha256': receipt['after_sha256'], 'git_head': receipt['git_head'],
                'receipt_sha256': receipt['content_sha256'], 'current_state_claimed': False}
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return failure('OUTCOME_UNKNOWN_DO_NOT_REPLAY')
