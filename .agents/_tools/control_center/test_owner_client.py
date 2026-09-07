#!/usr/bin/env python3
"""Static Owner client contracts before real browser verification."""
from __future__ import annotations
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]


def main():
    html = (ROOT / 'control-center/index.html').read_text()
    script = (ROOT / 'control-center/app.js').read_text()
    readme = (ROOT / 'control-center/README.md').read_text()
    checks = []
    def check(name, value): checks.append({'id': name, 'passed': bool(value)})

    check('five-bounded-journeys', all(f'id="{name}"' in html for name in ('orient', 'explain', 'settings', 'recovery', 'support')))
    check('no-raw-json-textarea', '<textarea' not in html and 'JSON textarea' not in html)
    check('no-broad-diagnostic-surface', all(value not in html.lower() for value in ('diagnostics', 'research inbox', 'approval queue', 'assembly workspace')))
    check('client-uses-owner-api-only', all(value in script for value in ('/api/owner/orient', '/api/owner/explain', '/api/owner/settings', '/api/owner/recovery', '/api/owner/support')))
    check('legacy-api-not-called', not re.search(r'api\("/api/(overview|research|lifecycle|transactions|memory)', script))
    check('untrusted-data-never-innerhtml', 'innerHTML' not in script and 'insertAdjacentHTML' not in script)
    check('token-removed-from-url', 'history.replaceState' in script and 'sessionStorage' in script)
    check('settings-review-before-apply', script.index('/api/owner/settings/review') < script.index('/api/owner/settings/apply'))
    check('recovery-review-before-apply', script.index('/api/owner/recovery/review') < script.index('/api/owner/recovery/apply'))
    check('settings-explicit-confirmation', 'settings-confirm' in html and 'settings-apply' in html and 'disabled' in html)
    check('recovery-explicit-confirmation', 'recovery-confirm' in html and 'recovery-apply' in html and 'disabled' in html)
    check('lost-response-lookup-no-replay', '/api/owner/settings/result' in script and 'Check historical result without replay' in html)
    check('temporality-rendered', 'Evidence temporality' in script and 'not historical receipts' in html)
    check('bounded-rendering', '.slice(0, 32)' in script and '.slice(0, 20)' in script)
    check('field-ranges-present', all(value in html for value in ('min="1024"', 'max="104857600"', 'min="60"', 'max="3600"')))
    check('limitations-disclosed', all(value in readme for value in ('repository-local', 'MCP is explicitly read-only', 'does not prove hosted')))

    result = {'ok': all(item['passed'] for item in checks), 'total': len(checks), 'results': checks}
    print(json.dumps(result, indent=2))
    return 0 if result['ok'] else 2


if __name__ == '__main__': raise SystemExit(main())
