"""Comparable synthetic recurrence; no field-rate or causal inference."""
import json
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from governed_learning import router_eval


def summarize(result):
    try:
        if result.get('ok') is not True or result.get('evidence_envelope') != 'synthetic-only':
            return router_eval.unknown('COMPARABILITY_UNESTABLISHED')
        rows = result['cases']
        if not isinstance(rows, list) or not 1 <= len(rows) <= 20:
            return router_eval.unknown('OBSERVATIONS_INVALID')
        seen = set(); groups = {}
        for row in rows:
            if set(row) != {'subject_kind','case_id','phenomenon','expected','actual','oracle_result'}:
                return router_eval.unknown('OBSERVATIONS_INVALID')
            if row['subject_kind'] != 'eval_case' or not re.fullmatch(r'case-[0-9]{1,3}',row['case_id']):
                return router_eval.unknown('OBSERVATIONS_INVALID')
            if row['case_id'] in seen:
                return router_eval.unknown('DUPLICATE_EXPOSURE')
            seen.add(row['case_id'])
            if row['expected'] not in router_eval.WORKFLOWS or row['actual'] not in router_eval.WORKFLOWS:
                return router_eval.unknown('OBSERVATIONS_INVALID')
            expected = 'MATCH' if row['expected'] == row['actual'] else 'MISMATCH'
            if row['oracle_result'] != expected or row['phenomenon'] not in {'audit-scope','positive-control'}:
                return router_eval.unknown('OBSERVATIONS_INVALID')
            group=groups.setdefault(row['phenomenon'],{'observed':0,'mismatches':0})
            group['observed']+=1;group['mismatches']+=expected=='MISMATCH'
        denominator = result.get('denominator')
        exposure = (type(denominator) is int and denominator == len(rows)
                    and result.get('denominator_unit') == 'unique-frozen-synthetic-case')
        count=sum(g['mismatches'] for g in groups.values())
        if result.get('mismatches') != count: return router_eval.unknown('OBSERVATIONS_INVALID')
        return {'ok':True,'authority':'advisory-only','evidence_envelope':'synthetic-only',
                'evidence_binding':'UNVERIFIED_PROGRAMMATIC_INPUT','groups':groups,
                'repeated_observation':count>1,
                'recurring_pattern':'SUPPORTED_WITHIN_SYNTHETIC_CORPUS' if any(g['mismatches']>1 for g in groups.values()) else 'NOT_ESTABLISHED',
                'corpus_fraction':{'numerator':count,'denominator':denominator} if exposure else 'UNKNOWN',
                'field_prevalence':'UNKNOWN','causal_identification':'NOT IDENTIFIABLE',
                'confounders':['PURPOSIVE_CORPUS_SELECTION','CORRELATED_LABEL_AUTHOR','SHARED_RESOLVER_VERSION'],
                'hypothesis':'KEYWORD_RANKING_IGNORES_NEGATED_INTENT' if groups.get('audit-scope',{}).get('mismatches',0) else 'UNKNOWN',
                'competing_explanation':'ORACLE_INTENT_INTERPRETATION',
                'discriminating_evidence':'HELD_OUT_NEGATION_AND_POSITIVE_CONTROLS_REVIEW'}
    except Exception:
        return router_eval.unknown('OBSERVATIONS_INVALID')


def run():
    source=router_eval.run()
    result=summarize(source)
    if result['ok']:
        result['evidence_binding']=source['evidence_binding']
        result['source_sha256']=source['source_sha256']
        result['corpus_id']=source['corpus_id']
    return result


if __name__=='__main__':
    result=run();print(json.dumps(result,sort_keys=True,indent=2))
    raise SystemExit(0 if result['ok'] else 2)
