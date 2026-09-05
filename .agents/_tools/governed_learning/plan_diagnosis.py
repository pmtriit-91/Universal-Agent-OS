"""Read-only plan evidence/dependency diagnosis, not a plan-quality oracle."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from governed_reasoning.contracts import validate_artifact
from governed_learning.inputs import EvidenceError, read_subject
from governed_learning.router_eval import unknown, DIMENSIONS


def diagnose(document):
    try:
        if validate_artifact('plan', document):
            return unknown('PLAN_CONTRACT_INVALID')
        seen = set()
        forward = duplicate = unsupported = 0
        for step in document['steps']:
            duplicate += step['step_id'] in seen
            forward += any(dep not in seen for dep in step['depends_on'])
            unsupported += not step['evidence_refs']
            seen.add(step['step_id'])
        reasons = []
        if duplicate: reasons.append('PLAN_DUPLICATE_STEP')
        if forward: reasons.append('PLAN_DEPENDENCY_NOT_PRIOR')
        if unsupported: reasons.append('PLAN_STEP_WITHOUT_EVIDENCE_REFERENCE')
        if document['uncertainties']: reasons.append('PLAN_DECLARED_UNCERTAINTY')
        return {'ok': True, 'authority': 'advisory-only', 'subject_kind': 'plan',
                'subject_id': document['receipt_id'], 'reason_codes': reasons,
                'step_count': len(document['steps']), 'steps_without_evidence': unsupported,
                'dimensions': dict.fromkeys(DIMENSIONS, 'UNKNOWN'),
                'causal_identification': 'NOT IDENTIFIABLE', 'field_prevalence': 'UNKNOWN',
                'plan_utility': 'UNKNOWN', 'evidence_truth': 'UNKNOWN',
                'evidence_binding': 'UNVERIFIED_PROGRAMMATIC_INPUT'}
    except Exception:
        return unknown('PLAN_INPUT_INVALID')


def run(root, relative, expected_hash):
    try:
        document, identity = read_subject(root, relative, expected_hash, 'plan')
        result = diagnose(document)
        if result['ok']: result.update(identity)
        return result
    except EvidenceError as error:
        return unknown(str(error))
    except Exception:
        return unknown('PLAN_INPUT_UNAVAILABLE')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument('--subject', required=True)
    parser.add_argument('--sha256', required=True)
    args = parser.parse_args()
    result = run(args.root, args.subject, args.sha256)
    print(json.dumps(result, sort_keys=True, indent=2))
    raise SystemExit(0 if result['ok'] else 2)
