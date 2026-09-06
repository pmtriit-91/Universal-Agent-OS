"""Seven recurrence counterexamples; never extrapolate synthetic exposure."""
import copy,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from governed_learning import recurrence as r,router_eval


class RecurrenceTests(unittest.TestCase):
    def setUp(self):self.result=router_eval.run()
    def test_bound_claim(self):
        x=r.run();self.assertTrue(x['ok']);self.assertEqual(x['corpus_fraction'],{'numerator':2,'denominator':6})
        self.assertEqual(x['field_prevalence'],'UNKNOWN');self.assertEqual(x['causal_identification'],'NOT IDENTIFIABLE')
    def test_duplicate(self):
        self.result['cases'].append(self.result['cases'][0]);self.assertFalse(r.summarize(self.result)['ok'])
    def test_missing_denominator(self):
        self.result.pop('denominator');self.assertEqual(r.summarize(self.result)['corpus_fraction'],'UNKNOWN')
    def test_wrong_exposure(self):
        self.result['denominator']=7;self.assertEqual(r.summarize(self.result)['corpus_fraction'],'UNKNOWN')
    def test_field_not_synthetic(self):
        self.result['evidence_envelope']='field';self.assertFalse(r.summarize(self.result)['ok'])
    def test_inconsistent_observation(self):
        self.result['cases'][0]['oracle_result']='MATCH';self.assertFalse(r.summarize(self.result)['ok'])
    def test_private_and_malformed(self):
        self.result['cases'][0]['phenomenon']='PRIVATE_CANARY';x=r.summarize(self.result)
        self.assertFalse(x['ok']);self.assertNotIn('PRIVATE_CANARY',json.dumps(x));self.assertFalse(r.summarize(None)['ok'])


if __name__=='__main__':unittest.main()
