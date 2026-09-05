"""Falsify comparator, provenance and privacy boundaries (13 bounded tests)."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from governed_learning import router_eval as ev


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.corpus = json.loads((ev.PACKAGE / 'fixtures/router-sem-01.json').read_text())
        self.registry = json.loads((ev.AGENT_ROOT / 'routing/workflow-registry.json').read_text())

    def test_witnessed_baseline(self):
        result = ev.run()
        self.assertTrue(result['ok'])
        self.assertEqual(result['mismatches'], 2)
        self.assertEqual(result['denominator'], 6)
        self.assertEqual([r['actual'] for r in result['cases'][:2]], ['planner', 'refactoring'])

    def test_repeatability(self):
        self.assertEqual(ev.run(), ev.run())

    def test_negative_comparator_control(self):
        result = ev.evaluate(self.corpus, self.registry, lambda *_: {'id': 'git-commit'})
        self.assertEqual(result['mismatches'], 6)
        self.assertEqual(result['evidence_binding'], 'UNVERIFIED_PROGRAMMATIC_INPUT')

    def test_oracle_control(self):
        expected = {r['input'].lower(): r['expected_workflow'] for r in self.corpus['cases']}
        result = ev.evaluate(self.corpus, self.registry, lambda text, _: {'id': expected[text]})
        self.assertEqual(result['mismatches'], 0)
        self.assertEqual(result['dimensions']['owner_outcome'], 'UNKNOWN')

    def test_duplicate_not_new_exposure(self):
        self.corpus['cases'].append(copy.deepcopy(self.corpus['cases'][0]))
        self.assertFalse(ev.evaluate(self.corpus, self.registry)['ok'])

    def test_extra_private_field(self):
        self.corpus['secret'] = 'PRIVATE_CANARY'
        output = ev.evaluate(self.corpus, self.registry)
        self.assertFalse(output['ok'])
        self.assertNotIn('PRIVATE_CANARY', json.dumps(output))

    def test_untrusted_actual(self):
        output = ev.evaluate(self.corpus, self.registry, lambda *_: {'id': 'PRIVATE_CANARY'})
        self.assertFalse(output['ok'])
        self.assertNotIn('PRIVATE_CANARY', json.dumps(output))

    def test_exception_redacted(self):
        def fail(*_): raise RuntimeError('PRIVATE_CANARY')
        output = ev.evaluate(self.corpus, self.registry, fail)
        self.assertFalse(output['ok'])
        self.assertNotIn('PRIVATE_CANARY', json.dumps(output))

    def test_registry_missing(self):
        self.assertFalse(ev.evaluate(self.corpus, {})['ok'])

    def test_corrupt_or_changed_corpus(self):
        with patch.object(ev, 'CORPUS_SHA256', '0' * 64):
            self.assertEqual(ev.run()['reason_codes'], ['FROZEN_CORPUS_CHANGED'])

    def test_oracle_basis_stale(self):
        with patch.object(ev, 'REGISTRY_SHA256', '0' * 64):
            self.assertEqual(ev.run()['reason_codes'], ['ORACLE_BASIS_CHANGED'])

    def test_resolver_source_stale(self):
        with patch.object(ev, 'RESOLVER_SHA256', '0' * 64):
            self.assertEqual(ev.run()['reason_codes'], ['RESOLVER_SOURCE_CHANGED'])

    def test_file_bound_and_symlink(self):
        with tempfile.TemporaryDirectory() as name:
            path = Path(name) / 'large';path.write_bytes(b'x' * 131073)
            with self.assertRaises(ValueError): ev.read_bounded(path)
            link = Path(name) / 'link';link.symlink_to(path)
            with self.assertRaises(ValueError): ev.read_bounded(link)


if __name__ == '__main__': unittest.main()
