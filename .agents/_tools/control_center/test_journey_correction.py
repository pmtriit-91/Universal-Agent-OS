#!/usr/bin/env python3
"""Owner adapter effects, privacy and truthful gate explanations on real fixtures."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent_os_transactions import TransactionService
from control_center.owner_surface import settings, explain, apply_settings, apply_recovery
from control_center.test_security_contracts import repository
from control_center.test_support import git
from context_memory.test_recovery import setup
from agent_os_context_memory import ContextMemoryService
import agent_os_mcp_server as mcp


def main():
    cases = []
    def check(name, value): cases.append({'id': name, 'passed': bool(value)})
    with tempfile.TemporaryDirectory(prefix='aos20-journeys-') as tmp:
        root, agent = repository(Path(tmp), 'settings')
        service = TransactionService(agent)
        initial = settings(service)
        check('settings-source-hash-is-file-hash', initial['source_refs'][0]['sha256'] == __import__('hashlib').sha256(service.target.read_bytes()).hexdigest())
        check('no-false-composite-coherence', initial['coherence'] == 'COHERENCE_UNVERIFIED')
        before = service.target.read_bytes()
        document = json.loads(before); document['project_id'] = 'alien'
        service.target.write_text(json.dumps(document))
        check('settings-project-substitution-hidden', not settings(service)['ok'])
        document['project_id'] = 'fixture-project'; document['budgets']['max_snapshot_bytes'] = -1
        service.target.write_text(json.dumps(document))
        check('invalid-consumer-value-not-advertised', not settings(service)['ok'])
        document = json.loads(before); document['capability_overrides'] = {'secret-private-material': 'disabled'}
        service.target.write_text(json.dumps(document))
        result = settings(service)
        check('unvalidated-private-override-not-displayed', not result['ok'] and 'secret-private-material' not in json.dumps(result))
        service.target.write_bytes(before)
        (root / 'marker.txt').write_text('changed')
        result = explain('settings', ContextMemoryService(agent), service)
        check('dirty-git-explained-before-plan', result['verdict'] == 'BLOCKED_OR_DEGRADED' and result['reason_codes'] == ['DIRTY_OR_UNAVAILABLE_GIT'])
        git(root, 'add', '.'); git(root, 'commit', '-qm', 'current fixture')
        review = service.plan_reviewed_settings({'budgets.plan_expiry_seconds': 120})['review']
        denied = apply_settings(service, review, False)
        check('confirmation-zero-effect', not denied['ok'] and service.target.read_bytes() == before)
        applied = apply_settings(service, review, True)
        check('bounded-applied-receipt-with-real-effect', applied['ok'] and applied['status'] == 'applied' and
              applied['temporality'] == 'HISTORICAL_RECEIPT' and applied['receipt_sha256'] and 'receipt' not in applied and
              json.loads(service.target.read_bytes())['budgets']['plan_expiry_seconds'] == 120)
        after = service.target.read_bytes()
        check('duplicate-no-effect', not apply_settings(service, review, True)['ok'] and service.target.read_bytes() == after)
        interrupted, plan = setup(Path(tmp) / 'recovery')
        review = interrupted.review_recovery(plan['plan_id'])['review']
        result = apply_recovery(interrupted, review, True)
        check('recovery-effect-without-raw-receipt', result['ok'] and result['outcome'] == 'rolled-back' and 'receipt' not in result and interrupted.verify_changes(plan['changes'], after=False))
        with patch.object(mcp, 'ContextMemoryService', return_value=ContextMemoryService(agent)), patch.object(mcp, 'TransactionService', return_value=service):
            value = mcp.tool_owner_explain({'topic': 'settings'})
        check('mcp-explain-same-service-semantics', value == explain('settings', ContextMemoryService(agent), service))
        command = [sys.executable, str(Path(__file__).resolve().parents[1] / 'agent_os_cli.py'), 'owner', 'explain', 'settings']
        value = subprocess.run(command, text=True, capture_output=True, timeout=15)
        check('cli-explain-real-entrypoint', value.returncode == 0 and json.loads(value.stdout) == mcp.tool_owner_explain({'topic': 'settings'}))
    result = {'ok': all(v['passed'] for v in cases), 'total': len(cases), 'results': cases}
    print(json.dumps(result, indent=2)); return 0 if result['ok'] else 2


if __name__ == '__main__': raise SystemExit(main())
