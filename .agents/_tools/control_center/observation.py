"""Finite read-only observation using Context validators and existing sources."""
from __future__ import annotations
from copy import copy
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import time

from control_center.read_projection import bounded, memory_projection, reference, token, version

MAX_FILE = 1024 * 1024
MAX_FILES = 32


class ReadWindow:
    def __init__(self, root):
        self.root = root.resolve()
        self.values = {}
        self.started = time.monotonic()

    def read(self, relative):
        if relative in self.values:
            return self.values[relative]
        if len(self.values) >= MAX_FILES or time.monotonic() - self.started > 8:
            raise ValueError('observation budget exceeded')
        path = self.root / relative
        if Path(relative).is_absolute() or '..' in Path(relative).parts:
            raise ValueError('unsafe source')
        if any(p.is_symlink() for p in (path, *path.parents) if p.is_relative_to(self.root)):
            raise ValueError('unsafe source')
        try:
            fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        except FileNotFoundError:
            self.values[relative] = None
            return None
        with os.fdopen(fd, 'rb') as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ValueError('not a regular source')
            raw = stream.read(MAX_FILE + 1)
        if len(raw) > MAX_FILE:
            raise ValueError('source exceeds bound')
        self.values[relative] = raw
        return raw

    def document(self, relative, default):
        raw = self.read(relative)
        return json.loads(raw) if raw is not None else default

    def refs(self):
        return [{'path': p, 'sha256': sha(raw), 'availability': 'OBSERVED' if raw is not None else 'UNAVAILABLE'}
                for p, raw in self.values.items() if reference({'path': p}) is not None]

    def changed(self):
        latest = ReadWindow(self.root)
        return any(latest.read(p) != raw for p, raw in self.values.items())


def sha(raw):
    return hashlib.sha256(raw).hexdigest() if raw is not None else None


def observe(service):
    """No handoff/receipt enumeration; no persisted observation cache or authority."""
    import agent_os_context_memory as engine
    started = datetime.now(timezone.utc).isoformat()
    window = ReadWindow(service.root)
    view = copy(service)
    view.read_bytes, view.document = window.read, window.document
    result = {'ok': False, 'coherence': 'INCOMPLETE', 'mutation_authority': False,
              'process_liveness': 'UNKNOWN', 'next_safe_action': 'REESTABLISH_CONTEXT_AUTHORITY'}
    try:
        binding = view.binding()
        project_id = token(binding.get('project_id'))
        if not project_id:
            raise ValueError('identity unavailable')
        manifest = view.document(engine.MANIFEST_REL, {})
        hot = view.document(engine.HOT_REL, {})
        ledger = view.document(engine.TASKS_REL, {})
        if manifest.get('project_id') != project_id or manifest.get('schema_version') != 1:
            raise ValueError('manifest project mismatch')
        if not isinstance(hot.get('records'), list) or len(hot['records']) > 100:
            raise ValueError('record budget exceeded')
        if not isinstance(ledger.get('tasks'), list) or len(ledger['tasks']) > 20:
            raise ValueError('task budget exceeded')
        errors, records = view.validate_store(hot, 'hot', project_id, verify_evidence=False)
        task_errors, task_stale, conflicts = view.validate_tasks(ledger, project_id)
        if errors or task_errors or conflicts:
            raise ValueError('owning validation failed')
        sources = manifest.get('sources', [])
        hot_source = next((v for v in sources if isinstance(v, dict) and v.get('tier') == 'hot'), None)
        if not hot_source or hot_source.get('path') != engine.HOT_REL:
            raise ValueError('hot source unavailable')
        matched = (hot_source.get('content_sha256') == sha(window.read(engine.HOT_REL))
                   and manifest.get('active_task_ledger') == engine.TASKS_REL
                   and manifest.get('active_task_ledger_sha256') == sha(window.read(engine.TASKS_REL)))
        head = view.head()
        state = 'FRESH' if matched and manifest.get('refreshed_commit') == head and not task_stale else 'STALE'
        result = memory_projection({'health': {'state': state, 'project_id': project_id, 'refreshed_commit': head},
                                    'context': {'ok': True, 'freshness_state': state, 'authoritative': False,
                                                'project_id': project_id, 'source_version': sha(window.read(engine.HOT_REL)),
                                                'records': records, 'tasks': ledger['tasks']}})
        result['validation_scope'] = 'HOT_STORE_TASK_LEDGER_SCHEMA_AND_SOURCE_HASHES'
        result['project'] = {'project_id': project_id, 'binding_sha256': sha(window.read(engine.BINDING_REL)),
                             'root_fingerprint': sha(str(service.root.resolve()).encode())}
        phase = next((r for r in records if r.get('id') == 'current-phase' and r.get('status') == 'active'), None)
        result['phase'] = {'state': 'UNKNOWN', 'source': engine.HOT_REL, 'record_id': 'current-phase'}
        if phase and len(phase.get('source_refs', [])) <= 4:
            # Verify the current evidence bytes before exposing declared phase labels.
            evidence = ReadWindow(service.root.parent)
            refs = phase['source_refs']
            verified = bool(refs) and all(reference(r) and sha(evidence.read(r['path'])) == r['sha256'] for r in refs)
            labels = [v for v in phase.get('tags', [])[:20] if token(v)]
            if verified and matched:
                result['phase'] = {'state': 'PROJECT_DECLARED', 'labels': labels, 'source': engine.HOT_REL,
                                   'record_id': 'current-phase', 'evidence': [reference(r) for r in refs],
                                   'authority': phase['authority'], 'free_text_hidden': True}
            if evidence.changed():
                result['phase']['state'] = 'STALE'
        from context_memory.recovery import JOURNAL
        journal = window.document('_runtime/context-memory/' + JOURNAL, None)
        result['recovery'] = {'state': 'NONE_OBSERVED', 'mutation_authority': False}
        if journal is not None:
            valid = (isinstance(journal, dict) and journal.get('content_sha256') == engine.receipt_hash(journal)
                     and isinstance(journal.get('plan_id'), str) and engine.PLAN_ID.fullmatch(journal['plan_id']))
            result['recovery'] = {'state': 'REVIEW_REQUIRED' if valid else 'UNKNOWN',
                                  'plan_id': journal['plan_id'] if valid else None,
                                  'transaction_domain': 'context-recovery', 'mutation_authority': False}
            result['next_safe_action'] = 'REVIEW_CONTEXT_RECOVERY' if valid else 'INSPECT_RECOVERY_AUTHORITY'
        result['source_refs'] = window.refs()
        if window.changed() or view.head() != head:
            result.update(ok=False, coherence='MIXED', freshness='STALE', next_safe_action='REFRESH_AND_REVIEW_AGAIN')
            result['phase']['state'] = 'STALE'
        result['limitations'].extend(['NO_FULL_HISTORY_OR_ALL_EVIDENCE_VALIDATION', 'DOMAIN_FRESHNESS_IS_SCOPE_BOUND'])
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        result.update(ok=False, coherence='INCOMPLETE', reason_codes=['OBSERVATION_UNAVAILABLE_OR_LIMITED'],
                      next_safe_action='INSPECT_CONTEXT_AUTHORITY')
    result.update(observed_from=started, observed_to=datetime.now(timezone.utc).isoformat(),
                  elapsed_seconds=round(time.monotonic() - window.started, 3), mutation_authority=False)
    return bounded(result)
