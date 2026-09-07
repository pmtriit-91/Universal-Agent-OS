#!/usr/bin/env python3
"""Real interrupted transactions and valid-state review substitution oracles."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import time
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import agent_os_context_memory as engine
from context_memory import recovery
from context_memory.test_recovery import setup, ids


def snapshot(service, plan):
    return {c['path']: service.read_bytes(c['path']) for c in plan['changes']}


def main():
    checks = []
    started = time.monotonic()
    def check(name, condition):
        checks.append({'id': name, 'passed': bool(condition)})
        print(name, bool(condition), flush=True)
    with tempfile.TemporaryDirectory(prefix='aos20-recovery-review-') as tmp:
        base = Path(tmp)
        s, p = setup(base / 'rollback')
        r = s.review_recovery(p['plan_id'])['review']
        check('meaningful-bound-review', r.get('operation') == 'upsert-record' and
              r.get('subject', {}).get('record_id') == 'new-work' and 'project' in r and
              r.get('expected_outcome') == 'rolled-back' and 'before_base64' not in json.dumps(r))
        before = snapshot(s, p)
        denial = s.recover_reviewed(r, False)
        check('confirmation-zero-effect', denial['reason_codes'] == ['WRITE_CONFIRMATION_REQUIRED'] and before == snapshot(s, p))
        foreign = base / 'copy' / '.agents'
        shutil.copytree(s.root.parent, foreign.parent)
        clone = engine.ContextMemoryService(foreign, now=s.now)
        rejected = clone.recover_reviewed(r, True)
        check('same-id-cloned-root-rejected', rejected.get('reason_codes') == ['RECOVERY_REVIEW_STALE'] and recovery.pending(clone) and before == snapshot(clone, p))
        journal = s.runtime / recovery.JOURNAL
        saved = journal.read_bytes()
        changed = json.loads(saved); changed['transaction_id'] = 'f' * 24
        changed['content_sha256'] = engine.receipt_hash(changed)
        journal.write_bytes(engine.json_bytes(changed))
        rejected = s.recover_reviewed(r, True)
        check('valid-new-journal-rejected', rejected.get('reason_codes') == ['RECOVERY_REVIEW_STALE'] and before == snapshot(s, p))
        journal.write_bytes(saved)
        for c in p['changes']:
            engine.atomic_bytes(s.path(c['path']), engine.decoded(c['after_base64']))
        full = snapshot(s, p)
        rejected = s.recover_reviewed(r, True)
        check('valid-target-version-change-rejected', rejected.get('reason_codes') == ['RECOVERY_REVIEW_STALE'] and full == snapshot(s, p))
        new_review = s.review_recovery(p['plan_id'])['review']
        result = s.recover_reviewed(new_review, True)
        check('fresh-review-rolls-back-exactly', result.get('outcome') == 'rolled-back' and ids(s) == ['prior-ack'] and not recovery.pending(s))
        before = snapshot(s, p)
        duplicate = s.recover_reviewed(new_review, True)
        check('duplicate-no-second-effect', duplicate.get('reason_codes') == ['CONTEXT_RECOVERY_NOT_PENDING'] and before == snapshot(s, p))

        s, p = setup(base / 'outcome', 'all-writes')
        r = s.review_recovery(p['plan_id'])['review']
        j = json.loads((s.runtime / recovery.JOURNAL).read_bytes())
        receipt = {'schema_version': 1, 'transaction_id': j['transaction_id'], 'plan_id': p['plan_id'],
                   'operation': p['operation'], 'status': 'applied', 'project_id': p['project_id'],
                   'changes': [{k: c[k] for k in ('path', 'before_sha256', 'after_sha256')} for c in p['changes']]}
        receipt['content_sha256'] = engine.receipt_hash(receipt)
        engine.atomic_bytes(s.receipts / (j['transaction_id'] + '.json'), engine.json_bytes(receipt))
        before = snapshot(s, p)
        rejected = s.recover_reviewed(r, True)
        check('receipt-changes-outcome-rejected', rejected.get('reason_codes') == ['RECOVERY_REVIEW_STALE'] and before == snapshot(s, p))
        refreshed = s.review_recovery(p['plan_id'])['review']
        result = s.recover_reviewed(refreshed, True)
        check('reviewed-finalize-preserves-ack', result.get('outcome') == 'finalized' and 'new-work' in ids(s) and before == snapshot(s, p))
        # An applied plan without its acknowledged receipt must never advertise rollback.
        jpath = s.runtime / recovery.JOURNAL
        engine.atomic_bytes(jpath, engine.json_bytes(j))
        (s.receipts / (j['transaction_id'] + '.json')).unlink()
        missing = s.review_recovery(p['plan_id'])
        check('missing-acknowledged-receipt-no-review', not missing.get('ok') and 'review' not in missing)
    output = {'ok': all(c['passed'] for c in checks), 'total': len(checks),
              'seconds': round(time.monotonic() - started, 3), 'results': checks}
    print(json.dumps(output, indent=2))
    return 0 if output['ok'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
