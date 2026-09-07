#!/usr/bin/env python3
"""CLI/MCP owner-surface parity and minimization contracts."""
from __future__ import annotations
import json
from pathlib import Path
import subprocess
import sys
import time

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parents[1]
sys.path.insert(0, str(TOOLS))

import agent_os_mcp_server as mcp


def cli(*arguments):
    value = subprocess.run([sys.executable, str(TOOLS / 'agent_os_cli.py'), *arguments],
                           cwd=ROOT, capture_output=True, text=True, timeout=20, check=False)
    try:
        return value.returncode, json.loads(value.stdout)
    except json.JSONDecodeError:
        return value.returncode, {'invalid_output': value.stdout, 'stderr': value.stderr}


def contains_key(value, forbidden):
    if isinstance(value, dict):
        return any(key in forbidden or contains_key(item, forbidden) for key, item in value.items())
    if isinstance(value, list):
        return any(contains_key(item, forbidden) for item in value)
    return False


def main():
    checks = []
    def check(name, value): checks.append({'id': name, 'passed': bool(value)})
    started = time.monotonic()

    status, cli_support = cli('owner', 'support')
    mcp_support = mcp.tool_owner_support({})
    check('support-matrix-cli-mcp-parity', status == 0 and cli_support == mcp_support)
    check('mcp-mutations-explicitly-unsupported', all(
        value['mcp'].startswith('UNSUPPORTED') for key, value in mcp_support['operations'].items()
        if key.startswith('reviewed-')))

    status, cli_state = cli('owner', 'orient')
    mcp_state = mcp.tool_context_memory_load({'tier': 'hot'})
    stable = ('project', 'coherence', 'phase', 'recovery', 'mutation_authority')
    check('bounded-state-cli-mcp-parity', status == 0 and all(cli_state.get(k) == mcp_state.get(k) for k in stable))
    check('owner-state-hides-free-text', not contains_key(cli_state, {'summary', 'notes', 'prompt', 'private'}))
    check('owner-state-bounded', len(json.dumps(cli_state).encode()) <= 262144 and cli_state.get('mutation_authority') is False)

    status, cli_settings = cli('settings', 'show')
    mcp_settings = mcp.tool_effective_settings({})
    check('settings-cli-mcp-parity', status == 0 and cli_settings == mcp_settings)
    check('settings-allowlist-only', not contains_key(cli_settings, {'default_mode', 'connectors', 'automation', 'discovery'}))
    check('settings-effects-explained', all({'field', 'value', 'category', 'consequence', 'control'} <= set(v)
                                           for v in cli_settings.get('settings', [])))

    check('mcp-warm-explicitly-unsupported', mcp.tool_context_memory_load({'tier': 'warm'}).get('reason_codes') == ['OWNER_HISTORY_TIER_UNSUPPORTED'])
    check('mcp-task-history-explicitly-unsupported', mcp.tool_context_memory_tasks({}).get('reason_codes') == ['BROAD_TASK_HISTORY_UNSUPPORTED'])
    check('mcp-handoff-history-explicitly-unsupported', mcp.tool_context_memory_handoffs({}).get('reason_codes') == ['BROAD_HANDOFF_HISTORY_UNSUPPORTED'])
    check('mcp-catalog-declares-owner-support', any(t.get('name') == 'agent_os/owner_support' for t in mcp.TOOLS))

    status, invalid = cli('settings', 'review', '/missing-owner-review.json')
    check('cli-review-input-fails-closed', status == 2 and invalid.get('reason_codes') == ['REVIEW_INPUT_INVALID'])
    status, invalid = cli('memory', 'review-recovery', '--plan', 'invalid')
    check('cli-recovery-review-fails-closed', status == 2 and invalid.get('reason_codes') == ['RECOVERY_REVIEW_UNAVAILABLE'])

    output = {'ok': all(v['passed'] for v in checks), 'total': len(checks),
              'seconds': round(time.monotonic() - started, 3), 'results': checks}
    print(json.dumps(output, indent=2))
    return 0 if output['ok'] else 2


if __name__ == '__main__': raise SystemExit(main())
