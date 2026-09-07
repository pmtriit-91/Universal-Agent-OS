#!/usr/bin/env python3
"""Real HTTP review-to-effect and bounded read adapter counterexamples."""
from __future__ import annotations
import json
from pathlib import Path
import runpy
import sys
import tempfile
import threading
import time
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent_os_capability_lifecycle import CapabilityLifecycleService
from agent_os_context_memory import ContextMemoryService
from agent_os_control_center import ControlCenterServer
from agent_os_transactions import TransactionService
from control_center.observation import observe
from control_center.test_security_contracts import repository, request
from context_memory.test_recovery import setup


def server(root):
    token = 'aos20-http-fixture-token-with-enough-entropy'
    transactions = TransactionService(root)
    capability = CapabilityLifecycleService(root)
    memory = ContextMemoryService(root)
    value = ControlCenterServer(('127.0.0.1', 0), token, 300, transactions, capability, memory)
    thread = threading.Thread(target=value.serve_forever, kwargs={'poll_interval': .02}, daemon=True)
    thread.start()
    return value, thread, token


def call(server, token, method, path, body=None):
    status, _, raw = request(server.server_address[1], method, path, token=token,
                             origin=server.origin if method == 'POST' else None,
                             body=json.dumps(body) if body is not None else None)
    return status, json.loads(raw)


def main():
    checks = []
    def check(name, value): checks.append({'id': name, 'passed': bool(value)})
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix='aos20-http-') as tmp:
        root, agent = repository(Path(tmp), 'settings')
        memory = ContextMemoryService(agent)
        plan = memory.plan_initialize(); assert plan.get('ok') and memory.apply(plan['plan']['plan_id'], True).get('ok')
        from control_center.test_support import git
        git(root, 'add', '.agents/project/context', '.agents/skills/project-memory/SKILL.md')
        git(root, 'commit', '-qm', 'context fixture')
        srv, thread, token = server(agent)
        try:
            status, read = call(srv, token, 'GET', '/api/owner/orient')
            direct = observe(memory)
            check('bounded-read-shared-semantics', status == 200 and all(read.get(k) == direct.get(k) for k in ('project', 'coherence', 'phase', 'recovery', 'mutation_authority')))
            status, support = call(srv, token, 'GET', '/api/owner/support')
            check('owner-support-matrix-bounded', status == 200 and support.get('semantics') == 'AOS20_OWNER_EXPERIENCE')
            status, settings = call(srv, token, 'GET', '/api/owner/settings')
            check('owner-settings-allowlist', status == 200 and {v['field'] for v in settings['settings']} == {'budgets.max_snapshot_bytes', 'budgets.plan_expiry_seconds'})
            status, explained = call(srv, token, 'GET', '/api/owner/explain?topic=context')
            check('owner-explanation-grounded', status == 200 and explained.get('source_refs') and explained.get('temporality') == 'CURRENT_OBSERVATION')
            status, broad = call(srv, token, 'GET', '/api/research')
            check('legacy-broad-read-unsupported', status == 422 and broad['reason_codes'] == ['LEGACY_BROAD_READ_UNSUPPORTED'])
            status, queue = call(srv, token, 'GET', '/api/transactions')
            check('raw-queue-explicitly-unsupported', status == 422 and queue['reason_codes'] == ['RAW_TRANSACTION_QUEUE_UNSUPPORTED'])
            status, old = call(srv, token, 'POST', '/api/transactions/' + 'a' * 24 + '/apply', {'confirm': True})
            check('plan-id-inference-removed', status == 409 and old['reason_codes'] == ['EXPLICIT_TRANSACTION_DOMAIN_REQUIRED'])
            status, reviewed = call(srv, token, 'POST', '/api/owner/settings/review', {'changes': {'budgets.max_snapshot_bytes': 2097152}})
            review = reviewed.get('review', {})
            check('settings-plan-returns-review-tuple', status == 201 and review.get('transaction_domain') == 'settings' and review.get('project', {}).get('project_id') == 'fixture-project')
            before = (agent / 'project' / 'skill-config.json').read_bytes()
            altered = dict(review); altered['transaction_domain'] = 'memory'
            status, rejected = call(srv, token, 'POST', '/api/owner/settings/apply', {'review': altered, 'confirm': True})
            check('domain-substitution-zero-effect', status == 409 and rejected['reason_codes'] == ['REVIEW_MISMATCH'] and before == (agent / 'project' / 'skill-config.json').read_bytes())
            status, applied = call(srv, token, 'POST', '/api/owner/settings/apply', {'review': review, 'confirm': True})
            after = json.loads((agent / 'project' / 'skill-config.json').read_text())
            check('reviewed-settings-exact-effect', status == 200 and applied.get('ok') and after['budgets']['max_snapshot_bytes'] == 2097152)
            status, result = call(srv, token, 'POST', '/api/owner/settings/result', {'review': review})
            check('lost-response-lookup-no-replay', status == 200 and result.get('temporality') == 'HISTORICAL_RECEIPT' and after == json.loads((agent / 'project' / 'skill-config.json').read_text()))
            status, unsupported = call(srv, token, 'POST', '/api/lifecycle/recover', {'confirm': True})
            check('generic-capability-recovery-unsupported', status == 409 and unsupported['reason_codes'] == ['CAPABILITY_RECOVERY_REVIEW_UNSUPPORTED'])
            status, unsupported = call(srv, token, 'POST', '/api/memory/refresh/plan', {})
            check('legacy-memory-control-unsupported', status == 409 and unsupported['reason_codes'] == ['OWNER_CONTROL_UNSUPPORTED'])
            oversized = '{"changes":{"x":"' + 'z' * 66000 + '"}}'
            status, _, _ = request(srv.server_address[1], 'POST', '/api/settings/plan', token=token, origin=srv.origin, body=oversized)
            check('review-request-byte-bound', status == 400)
        finally:
            srv.shutdown(); thread.join(5); srv.server_close()

        interrupted, plan = setup(Path(tmp) / 'recovery')
        srv, thread, token = server(interrupted.root)
        try:
            status, review_result = call(srv, token, 'POST', '/api/owner/recovery/review', {'plan_id': plan['plan_id']})
            review = review_result.get('review', {})
            check('recovery-review-via-owning-service', status == 200 and review.get('transaction_domain') == 'context-recovery')
            altered = dict(review); altered['expected_outcome'] = 'finalized'
            status, rejected = call(srv, token, 'POST', '/api/owner/recovery/apply', {'review': altered, 'confirm': True})
            check('recovery-effect-substitution-zero-effect', status == 409 and rejected['reason_codes'] == ['RECOVERY_REVIEW_STALE'])
            status, recovered = call(srv, token, 'POST', '/api/owner/recovery/apply', {'review': review, 'confirm': True})
            check('reviewed-recovery-exact-effect', status == 200 and recovered.get('outcome') == 'rolled-back')
        finally:
            srv.shutdown(); thread.join(5); srv.server_close()

        _, other = repository(Path(tmp), 'foreign')
        try:
            bad = ControlCenterServer(('127.0.0.1', 0), 'token-long-enough', 300,
                                      TransactionService(agent), CapabilityLifecycleService(other), ContextMemoryService(agent))
        except ValueError:
            bad = None
        check('cross-root-services-rejected', bad is None)
    output = {'ok': all(c['passed'] for c in checks), 'total': len(checks),
              'seconds': round(time.monotonic() - started, 3), 'results': checks}
    print(json.dumps(output, indent=2))
    return 0 if output['ok'] else 2


if __name__ == '__main__': raise SystemExit(main())
