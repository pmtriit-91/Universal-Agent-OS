"""Classification counterexamples; never equate missing evidence with PASS."""
import json
from growth import classify


def main():
    base = {'timed_out': False, 'protocol_errors': [], 'streams_closed': True,
            'return_code': 0, 'worker_result': {'complete': True, 'ok': True}}
    cases = [
        ('positive', base, 'PASS'),
        ('timeout', dict(base, timed_out=True), 'TIMEOUT_OR_INCOMPLETE_EVIDENCE'),
        ('missing', dict(base, worker_result=None), 'TIMEOUT_OR_INCOMPLETE_EVIDENCE'),
        ('truncated', dict(base, streams_closed=False), 'TIMEOUT_OR_INCOMPLETE_EVIDENCE'),
        ('protocol', dict(base, protocol_errors=['bad']), 'TIMEOUT_OR_INCOMPLETE_EVIDENCE'),
        ('assertion', dict(base, return_code=2, worker_result={'complete': True, 'ok': False}), 'PRODUCT_FAILURE'),
        ('infra', dict(base, return_code=2, worker_result={'complete': True, 'ok': False, 'infrastructure_failure': True}), 'INFRASTRUCTURE_FAILURE'),
        ('incomplete', dict(base, worker_result={'ok': True}), 'TIMEOUT_OR_INCOMPLETE_EVIDENCE'),
    ]
    results = [{'id': name, 'passed': classify(value) == expected} for name, value, expected in cases]
    print(json.dumps({'ok': all(r['passed'] for r in results), 'results': results}))
    return 0 if all(r['passed'] for r in results) else 2


if __name__ == '__main__':
    raise SystemExit(main())
