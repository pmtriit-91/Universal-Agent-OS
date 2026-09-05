"""Eight tests separate source freshness from usage or semantic quality."""
import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from governed_learning import memory_diagnosis as md
from governed_learning.router_eval import AGENT_ROOT


class MemoryTests(unittest.TestCase):
    def setUp(self):
        record=json.loads((AGENT_ROOT/'project/context/hot.json').read_text())['records'][0]
        self.store={'schema_version':1,'project_id':record['project_id'],'tier':'hot','records':[record]}
        self.refs=record['source_refs']
        self.hashes={(r['path'],r['sha256'],r.get('git_commit')):r['sha256'] for r in self.refs}

    def test_current_not_used(self):
        r=md.diagnose(self.store,self.hashes)
        self.assertTrue(r['ok']);self.assertEqual(r['source_states']['current'],len(self.refs))
        self.assertEqual(r['memory_usage'],'UNKNOWN');self.assertEqual(r['semantic_accuracy'],'UNKNOWN')

    def test_missing_not_failure(self):
        r=md.diagnose(self.store)
        self.assertEqual(r['source_states']['unknown'],len(self.refs))
        self.assertEqual(r['dimensions']['task_completion'],'UNKNOWN')

    def test_stale_source(self):
        r=md.diagnose(self.store,{k:'0'*64 for k in self.hashes})
        self.assertIn('MEMORY_SOURCE_HASH_MISMATCH',r['reason_codes'])
        self.assertEqual(r['causal_identification'],'NOT IDENTIFIABLE')

    def test_duplicate_subject(self):
        self.store['records']*=2
        self.assertFalse(md.diagnose(self.store)['ok'])

    def test_duplicate_reference_not_exposure(self):
        self.store['records'][0]['source_refs']*=2
        self.assertEqual(md.diagnose(self.store,self.hashes)['unique_active_source_refs'],len(self.hashes))

    def test_historical_not_current_demand(self):
        self.store['records'][0]['status']='archived'
        self.assertEqual(md.diagnose(self.store)['unique_active_source_refs'],0)

    def test_private_payload_not_echoed(self):
        self.store['records'][0]['summary']='PRIVATE_CANARY'
        output=json.dumps(md.diagnose(self.store,self.hashes))
        self.assertNotIn('PRIVATE_CANARY',output)
        self.store['secret']='PRIVATE_CANARY'
        self.assertFalse(md.diagnose(self.store)['ok'])

    def test_bound_and_malformed(self):
        for value in [None,[],{}, {'schema_version':True}, {**self.store,'records':self.store['records']*65}]:
            self.assertFalse(md.diagnose(value)['ok'])


if __name__=='__main__':unittest.main()
