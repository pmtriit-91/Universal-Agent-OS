"""Classification counterexamples; never equate missing evidence with PASS."""
import json
from growth import classify, valid_result, accepted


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
    results.append({'id': 'resource-incomplete', 'passed': classify(dict(base, worker_result={
        'complete':True, 'ok':True, 'evidence_complete':False})) == 'TIMEOUT_OR_INCOMPLETE_EVIDENCE'})
    results.append({'id':'stale-load-rejected', 'passed':not valid_result('load',
        {'ok':True, 'authoritative':False, 'freshness_state':'STALE'})})
    results.append({'id':'fresh-doctor-required', 'passed':not valid_result('doctor', {'ok':True, 'state':'STALE'})})
    good={'operation':'load', 'seconds':1, 'valid':True, 'output_bytes':65536,
          'resources':{'complete':True,'rss_upper_bound_bytes':512*1024*1024}}
    results.extend([{'id':'at-budget','passed':accepted(good)},
        {'id':'output-over-budget','passed':not accepted(dict(good,output_bytes=65537))},
        {'id':'memory-over-budget','passed':not accepted(dict(good,resources={
            'complete':True,'rss_upper_bound_bytes':512*1024*1024+1}))},
        {'id':'latency-over-budget','passed':not accepted(dict(good,seconds=10.001))}])
    print(json.dumps({'ok': all(r['passed'] for r in results), 'results': results}))
    return 0 if all(r['passed'] for r in results) else 2


if __name__ == '__main__':
    raise SystemExit(main())
