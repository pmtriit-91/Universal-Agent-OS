#!/usr/bin/env python3
"""Bounded AOS20 baseline counterexamples, not production exploit assertions.

Uses real HTTP dispatch/read composition with explicit domain service doubles.
No production project writes or remote HTTP. Results remain observations even
when a later remediation makes a baseline gap no longer reproducible.
"""
from __future__ import annotations

import argparse
import hashlib
import http.client
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
from agent_os_control_center import ControlCenterServer
from agent_os_domain import memory_snapshot
from control_center.read_projection import memory_projection

PLAN = 'a' * 24
FILES = ['_tools/agent_os_control_center.py', '_tools/agent_os_domain.py',
         'control-center/app.js', '_tools/agent_os_transactions.py',
         '_tools/context_memory/recovery.py',
         '_tools/capability_lifecycle/transaction_engine.py',
         '_tools/control_center/baseline_probe.py']


def hashes():
    return {p: hashlib.sha256((TOOLS.parent / p).read_bytes()).hexdigest() for p in FILES}


class DomainDouble:
    """Only route selection is observed; never substitutes for engine validation."""
    def __init__(self, root, name):
        self.root, self.name = root, name
        self.plans, self.receipts = root / name / 'plans', root / name / 'receipts'
        self.plans.mkdir(parents=True)
        self.receipts.mkdir()
        self.current_journal = 'reviewed-A'
        self.calls = []

    def queue(self):
        return {'ok': True, 'plans': [], 'receipts': []}

    def project_id(self):
        return 'fixture-project'

    def document(self, relative, default):
        return {'project_id': 'fixture-project'} if relative == 'project/project-binding.json' else default

    def binding(self):
        return {'project_id': 'fixture-project'}

    def apply(self, plan, confirm):
        self.calls.append((plan, confirm))
        return {'ok': True, 'selected_domain': self.name, 'plan_id': plan,
                'engine_effect_executed': False}

    apply_settings = apply

    def recover(self, confirm):
        self.calls.append((self.current_journal, confirm))
        return {'ok': True, 'selected_journal': self.current_journal,
                'engine_effect_executed': False}

    def doctor(self):
        return {'state': 'FRESH', 'source_version': 'before', 'task_count': 0}

    def load(self, _tier):
        return {'ok': True, 'authoritative': True, 'freshness_state': 'FRESH',
                'source_version': 'after', 'records': [], 'tasks': [{'id': 'arrived'}]}

    def list_handoffs(self):
        return {'ok': True, 'handoffs': []}


def request(server, method, path, body=None):
    connection = http.client.HTTPConnection('127.0.0.1', server.server_address[1], timeout=5)
    headers = {'Authorization': 'Bearer fixture-token', 'Origin': server.origin,
               'Content-Type': 'application/json'}
    try:
        connection.request(method, path, body=json.dumps(body) if body is not None else None,
                           headers=headers)
        response = connection.getresponse()
        return response.status, json.loads(response.read())
    finally:
        connection.close()


def observe():
    before = hashes()
    findings = []
    def record(identifier, observed, boundary, detail):
        findings.append({'id': identifier, 'gap_observed': bool(observed),
                         'evidence_scope': boundary, 'detail': detail})
    with tempfile.TemporaryDirectory(prefix='aos20-baseline-') as tmp:
        base = Path(tmp)
        settings, capability, memory = [DomainDouble(base, n) for n in ('settings', 'capability', 'memory')]
        server = ControlCenterServer(('127.0.0.1', 0), 'fixture-token', 300,
                                     settings, capability, memory)
        rejected_root = False
        try:
            ControlCenterServer(('127.0.0.1', 0), 'fixture-token', 300,
                                DomainDouble(base / 'foreign', 'settings'), capability, memory)
        except ValueError:
            rejected_root = True
        record('F01-project-root-mismatch', not rejected_root, 'real constructor; injected service doubles',
               'Remediated only when constructor rejects distinct service roots before serving.')
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            (settings.plans / f'{PLAN}.json').write_text(json.dumps({'plan_id': PLAN, 'status': 'pending-approval'}))
            _, first = request(server, 'POST', f'/api/transactions/{PLAN}/apply', {'confirm': True})
            (memory.plans / f'{PLAN}.json').write_text('{}')
            _, second = request(server, 'POST', f'/api/transactions/{PLAN}/apply', {'confirm': True})
            record('F02-domain-inference', first.get('reason_codes') != ['EXPLICIT_TRANSACTION_DOMAIN_REQUIRED'] or second.get('reason_codes') != ['EXPLICIT_TRANSACTION_DOMAIN_REQUIRED'],
                   'real HTTP dispatcher; no engine mutation',
                   'Same request switches service when memory plan file appears. No valid hash collision or wrong production effect established.')
            sentinel = 'password=synthetic-aos20-private-canary'
            (memory.plans / f'{PLAN}.json').write_text(json.dumps({'plan_id': PLAN, 'private_diagnostic': sentinel}))
            status, queue = request(server, 'GET', '/api/transactions')
            record('F03-raw-plan-disclosure', sentinel in json.dumps(queue) or queue.get('reason_codes') != ['RAW_TRANSACTION_QUEUE_UNSUPPORTED'],
                   'real HTTP queue serialization; synthetic file',
                   'Authenticated queue returns arbitrary private plan field without minimization. No external exfiltration claimed.')
            capability.current_journal = 'new-B-after-review'
            _, recovered = request(server, 'POST', '/api/lifecycle/recover', {'confirm': True})
            record('F04-recovery-target-unbound', recovered.get('reason_codes') != ['CAPABILITY_RECOVERY_REVIEW_UNSUPPORTED'],
                   'real HTTP; recovery service double',
                   'Confirmation has no reviewed transaction/state/effect binding; service selects current journal. Engine safety not falsified.')
        finally:
            server.shutdown()
            thread.join(timeout=5)
            server.server_close()
        composed = memory_projection({'health': memory.doctor(), 'context': memory.load('hot')})
        record('F05-composite-no-witness', composed.get('coherence') not in {'COHERENCE_UNVERIFIED', 'MIXED', 'INCOMPLETE'},
               'controlled sequential domain observations through current projection',
               'Remediated only when composition discloses lack of joint witness or incompatibility.')
        app = (TOOLS.parent / 'control-center/app.js').read_text()
        record('F06-raw-review-and-settings-advertising',
               'JSON.stringify(d,null,2)' in app and 'form.default_mode.value' in app,
               'source observation; usability not measured',
               'Diagnostic raw-object rendering and settings field control exist; execution consumer for default_mode not established by inventory.')
    stable = before == hashes()
    return {'schema_version': 1, 'phase': 'AOS20', 'complete': stable, 'source_unchanged': stable,
            'classification': 'REMEDIATION_REQUIRED' if any(f['gap_observed'] for f in findings) else 'NO_BASELINE_GAP_OBSERVED',
            'source_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=TOOLS.parent.parent, text=True).strip(),
            'source_hashes': before, 'observations': findings,
            'claims': {'production_exploit': False, 'actual_user_usability': False,
                       'hosted': False, 'production_project_mutation': False,
                       'critic_relation': 'correlated-executor-with-correlated-source-review'}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = observe()
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
    return 0 if result['complete'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
