"""Bounded same-host reconciliation in the existing Context transaction domain."""
from __future__ import annotations
from copy import deepcopy
import json
from pathlib import Path
import secrets
import re

JOURNAL = 'active-transaction.json'
MAX_PLAN_BYTES = 16 * 1024 * 1024


def _engine():
    import agent_os_context_memory
    return agent_os_context_memory


def pending(service):
    path = service.runtime / JOURNAL
    return path.exists() or path.is_symlink()


def _read(path, limit):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > limit:
        raise ValueError('unavailable or oversized recovery input')
    with path.open('rb') as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise ValueError('oversized recovery input')
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError('invalid recovery input')
    return value


def begin(service, plan):
    engine = _engine()
    if pending(service):
        raise ValueError('recovery required')
    value = {'schema_version': 1, 'plan_id': plan['plan_id'],
             'plan_sha256': plan['content_sha256'], 'transaction_id': secrets.token_hex(12)}
    value['content_sha256'] = engine.receipt_hash(value)
    engine.atomic_bytes(service.runtime / JOURNAL, engine.json_bytes(value))
    return value


def clear(service):
    (service.runtime / JOURNAL).unlink()


def _inputs(service, plan_id):
    engine = _engine()
    if engine.PLAN_ID.fullmatch(plan_id or '') is None:
        raise ValueError('invalid plan id')
    journal = _read(service.runtime / JOURNAL, 2048)
    if (set(journal) != {'schema_version', 'plan_id', 'plan_sha256', 'transaction_id', 'content_sha256'}
            or journal['schema_version'] != 1 or journal['plan_id'] != plan_id
            or journal['content_sha256'] != engine.receipt_hash(journal)
            or engine.PLAN_ID.fullmatch(str(journal['transaction_id'])) is None):
        raise ValueError('journal mismatch')
    path = service.plans / f'{plan_id}.json'
    plan = _read(path, MAX_PLAN_BYTES)
    if plan.get('content_sha256') != engine.receipt_hash(plan) or plan.get('status') not in {'pending-approval', 'applied', 'failed'}:
        raise ValueError('plan mismatch')
    original = deepcopy(plan)
    original['status'] = 'pending-approval'
    original['content_sha256'] = engine.receipt_hash(original)
    if original['content_sha256'] != journal['plan_sha256']:
        raise ValueError('original plan mismatch')
    # Validate operation semantics against its pinned before-image, not mixed targets.
    before = {c['path']: engine.decoded(c['before_base64']) for c in original.get('changes', [])}
    view = engine.ContextMemoryService(service.root, now=service.now)
    read, document = view.read_bytes, view.document
    view.read_bytes = lambda relative: before[relative] if relative in before else read(relative)
    view.document = lambda relative, default: (json.loads(before[relative]) if before[relative] is not None else default) if relative in before else document(relative, default)
    if view.validate_plan(original, plan_id):
        raise ValueError('invalid canonical plan')
    if (service.head() != plan['git_head']
            or service.binding().get('project_id') != plan['project_id']
            or engine.sha256_bytes(service.read_bytes(engine.CORE_MANIFEST_REL) or b'') != plan['core_manifest_sha256']):
        raise ValueError('recovery authority changed')
    for change in plan['changes']:
        target = service.path(change['path'])
        if target.is_symlink() or (target.exists() and not target.is_file()):
            raise ValueError('unsafe recovery target')
        raw = service.read_bytes(change['path'])
        digest = engine.sha256_bytes(raw) if raw is not None else None
        if digest not in {change['before_sha256'], change['after_sha256']}:
            raise ValueError('recovery byte conflict')
    return journal, plan, path


def _receipt(service, journal, plan):
    engine = _engine()
    path = service.receipts / f"{journal['transaction_id']}.json"
    if not path.exists() and not path.is_symlink():
        return None
    value = _read(path, 65536)
    expected_changes = [{'path': c['path'], 'before_sha256': c['before_sha256'], 'after_sha256': c['after_sha256']} for c in plan['changes']]
    if (value.get('content_sha256') != engine.receipt_hash(value)
            or value.get('transaction_id') != journal['transaction_id']
            or value.get('plan_id') != plan['plan_id'] or value.get('status') != 'applied'
            or value.get('project_id') != plan['project_id'] or value.get('operation') != plan['operation']
            or value.get('changes') != expected_changes or not service.verify_changes(plan['changes'], after=True)):
        raise ValueError('receipt conflict')
    return value


def _review(service, plan_id):
    """Recompute the owner-facing recovery effect under the engine lock."""
    journal, plan, _ = _inputs(service, plan_id)
    receipt = _receipt(service, journal, plan)
    state = []
    engine = _engine()
    if (plan['status'] == 'applied' and receipt is None) or (plan['status'] == 'failed' and receipt is not None):
        raise ValueError('acknowledgement conflict')
    if receipt is not None and service.doctor().get('state') not in {'FRESH', 'STALE'}:
        raise ValueError('invalid recovered state')
    identifiers = {'upsert-record': ('record_id', 'tier'), 'claim-task': ('task_id', 'owner'),
                   'continue-task': ('task_id', 'owner'), 'handoff': ('task_id',),
                   'rekey-task': ('task_id',), 'compact': ('summary_id',),
                   'initialize': (), 'refresh': (), 'migrate-task-ledger': (), 'rollback-task-ledger': ()}
    if plan['operation'] not in identifiers or not 1 <= len(plan['changes']) <= 20:
        raise ValueError('review scope unsupported')
    subject = {}
    for key in identifiers[plan['operation']]:
        value = plan.get('metadata', {}).get(key)
        if (not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}', value)
                or re.search(r'password|credential|secret|bearer', value, re.I)):
            raise ValueError('review label unavailable')
        subject[key] = value
    binding = service.binding()
    if not isinstance(binding.get('project_id'), str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}', binding['project_id']):
        raise ValueError('review identity unavailable')
    for change in plan['changes']:
        if (len(change['path']) > 200 or not re.fullmatch(r'[A-Za-z0-9_./-]+', change['path'])
                or re.search(r'password|credential|secret|bearer', change['path'], re.I)):
            raise ValueError('review scope label unavailable')
        raw = service.read_bytes(change['path'])
        state.append({'path': change['path'], 'sha256': engine.sha256_bytes(raw) if raw is not None else None,
                      'result_sha256': change['after_sha256' if receipt is not None else 'before_sha256']})
    value = {
        'schema_version': 1,
        'project_id': plan['project_id'],
        'project': {'project_id': plan['project_id'], 'binding_sha256': engine.canonical_hash(binding),
                    'root_fingerprint': engine.sha256_bytes(str(service.root.resolve()).encode())},
        'transaction_domain': 'context-recovery',
        'authority': 'ContextMemoryService.recover',
        'operation': plan['operation'],
        'subject': subject,
        'plan_id': plan_id,
        'plan_version': plan['content_sha256'],
        'transaction_id': journal['transaction_id'],
        'target_state': state,
        'expected_outcome': 'finalized' if receipt is not None else 'rolled-back',
        'consequence': 'PRESERVE_ACKNOWLEDGED_EFFECT_CLEAR_JOURNAL' if receipt is not None else 'RESTORE_EXACT_BEFORE_IMAGE_CLEAR_JOURNAL',
        'receipt_sha256': receipt.get('content_sha256') if receipt is not None else None,
        'preconditions': {'git_head': plan['git_head'], 'core_manifest_sha256': plan['core_manifest_sha256'],
                          'engine_sha256': engine.sha256_bytes(Path(__file__).read_bytes())},
        'affected_scope': [c['path'] for c in plan['changes']],
        'mutation_authority': False,
    }
    value['review_sha256'] = engine.receipt_hash(value)
    if len(engine.json_bytes(value)) > 65536:
        raise ValueError('review output exceeds bound')
    return value


def review(service, plan_id):
    try:
        lock = service.acquire_lock()
    except _engine().TransactionLockError as error:
        return {'ok': False, 'reason_codes': [error.reason_code], 'mutation_authority': False}
    except OSError:
        return {'ok': False, 'reason_codes': ['RECOVERY_REVIEW_UNAVAILABLE'], 'mutation_authority': False}
    try:
        return {'ok': True, 'review': _review(service, plan_id)}
    except (OSError, ValueError, KeyError, TypeError):
        return {'ok': False, 'reason_codes': ['RECOVERY_REVIEW_UNAVAILABLE'], 'mutation_authority': False}
    finally:
        service.release_lock(lock)


def recover(service, plan_id, confirm, expected_review=None):
    if not confirm or (expected_review is not None and confirm is not True):
        return {'ok': False, 'reason_codes': ['WRITE_CONFIRMATION_REQUIRED']}
    engine = _engine()
    try:
        lock = service.acquire_lock()
    except engine.TransactionLockError as error:
        return {'ok': False, 'reason_codes': [error.reason_code]}
    try:
        if not pending(service):
            return {'ok': False, 'reason_codes': ['CONTEXT_RECOVERY_NOT_PENDING']}
        if expected_review is not None:
            current = _review(service, plan_id)
            if current != expected_review:
                return {'ok': False, 'reason_codes': ['RECOVERY_REVIEW_STALE']}
        journal, plan, path = _inputs(service, plan_id)
        receipt = _receipt(service, journal, plan)
        if plan['status'] == 'applied' and receipt is None:
            raise ValueError('acknowledged receipt missing')
        if receipt is not None:
            if plan['status'] == 'failed':
                raise ValueError('failed transaction receipt conflict')
            health = service.doctor()
            if health['state'] not in {'FRESH', 'STALE'}:
                raise ValueError('invalid recovered state')
            plan['status'] = 'applied'
            outcome = 'finalized'
        else:
            # No acknowledgement was emitted; restore the exact before-image.
            if not service.restore(plan['changes']) or not service.verify_changes(plan['changes'], after=False):
                raise ValueError('rollback incomplete')
            plan['status'] = 'failed'
            outcome = 'rolled-back'
        plan['content_sha256'] = engine.receipt_hash(plan)
        engine.atomic_bytes(path, engine.json_bytes(plan))
        clear(service)
        return {'ok': True, 'outcome': outcome, 'plan_id': plan_id,
                'transaction_id': journal['transaction_id'], 'receipt': receipt,
                'acknowledged_effect_preserved': receipt is not None,
                'review': expected_review,
                'commit_created': False, 'push_performed': False}
    except (OSError, ValueError, KeyError, TypeError):
        return {'ok': False, 'reason_codes': ['CONTEXT_RECOVERY_CONFLICT_OR_INCOMPLETE']}
    finally:
        service.release_lock(lock)
