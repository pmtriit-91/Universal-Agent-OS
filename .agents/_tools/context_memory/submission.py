"""Explicit bounded new-record submission through existing Context transactions."""
from copy import deepcopy
import math
import random
import time

from context_memory import recovery


def submit_record(service, proposal, confirm, *, deadline_seconds=30, max_attempts=32):
    import agent_os_context_memory as engine
    started = time.monotonic()
    attempts = 0
    conflicts = 0
    def result(value):
        elapsed = time.monotonic() - started
        return {**value, 'submission': {'attempts': attempts, 'pre_effect_conflicts': conflicts,
                'elapsed_seconds': round(elapsed, 6), 'within_deadline': elapsed <= deadline_seconds}}
    if not confirm:
        return {'ok': False, 'reason_codes': ['WRITE_CONFIRMATION_REQUIRED']}
    if (type(deadline_seconds) not in (int, float) or not math.isfinite(deadline_seconds)
            or not 0 < deadline_seconds <= 30 or type(max_attempts) is not int or not 1 <= max_attempts <= 64):
        return {'ok': False, 'reason_codes': ['CONTEXT_SUBMISSION_BOUND_INVALID']}
    if not isinstance(proposal, dict) or proposal.get('tier') not in engine.TIERS:
        return {'ok': False, 'reason_codes': ['CONTEXT_PROPOSAL_INVALID']}
    proposal = deepcopy(proposal)
    head = service.head()
    while attempts < max_attempts and time.monotonic() - started < deadline_seconds:
        attempts += 1
        try:
            lock = service.acquire_lock()
        except engine.TransactionLockError as error:
            if error.reason_code != 'TRANSACTION_LOCK_BUSY':
                return result({'ok': False, 'reason_codes': [error.reason_code]})
            lock = None
        if lock is not None:
            try:
                if service.head() != head:
                    return result({'ok': False, 'reason_codes': ['STALE_GIT_HEAD']})
                if recovery.pending(service):
                    return result({'ok': False, 'reason_codes': ['CONTEXT_RECOVERY_REQUIRED']})
                records = service.document(engine.TIER_PATHS[proposal['tier']], {}).get('records', [])
                if any(isinstance(r, dict) and r.get('id') == proposal.get('id') for r in records):
                    return result({'ok': False, 'reason_codes': ['CONTEXT_RECORD_ALREADY_EXISTS']})
                planned = service.plan_upsert(proposal)
                if not planned.get('ok'):
                    return result(planned)
            finally:
                service.release_lock(lock)
            if time.monotonic() - started >= deadline_seconds:
                return result({'ok': False, 'reason_codes': ['CONTEXT_SUBMISSION_DEADLINE'],
                               'pending_plan_id': planned['plan']['plan_id']})
            applied = service.apply(planned['plan']['plan_id'], True)
            if applied.get('ok'):
                # Preserve acknowledgement even if the final operation crossed the
                # caller deadline; within_deadline remains a separate liveness oracle.
                return result(applied)
            codes = set(applied.get('reason_codes', []))
            if not codes or not codes <= {'TRANSACTION_BUSY', 'TRANSACTION_LOCK_BUSY', 'STALE_TARGET_HASH'}:
                return result(applied)
        conflicts += 1
        remaining = deadline_seconds - (time.monotonic() - started)
        if remaining > 0 and attempts < max_attempts:
            delay = min(.8, .05 * (2 ** min(conflicts, 4)))
            time.sleep(min(remaining, random.SystemRandom().uniform(delay / 2, delay)))
    return result({'ok': False, 'reason_codes': ['CONTEXT_SUBMISSION_BOUND_EXHAUSTED']})
