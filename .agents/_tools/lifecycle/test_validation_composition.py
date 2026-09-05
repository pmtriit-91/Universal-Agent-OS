#!/usr/bin/env python3
"""Routing composition preserves public checks and short-circuit coverage."""
import contextlib
import importlib.util
import io
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location('routing_sync', ROOT / 'validate-routing-sync.py')
routing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(routing)


class CompositionTests(unittest.TestCase):
    def run_cli(self, core, vendor, skill, skip=False):
        output = io.StringIO()
        with patch.object(routing, 'verify_core', return_value=core) as check_core, \
             patch.object(routing, 'verify_vendors', return_value=vendor) as check_vendor, \
             patch.object(routing, 'validate_skills', return_value=skill) as check_skill, \
             patch.object(routing, 'validate_paths', return_value={'ok': True}), \
             patch.object(sys, 'argv', ['routing'] + (['--skip-manifest'] if skip else [])), \
             contextlib.redirect_stdout(output), self.assertRaises(SystemExit) as exit_result:
            routing.main()
        return json.loads(output.getvalue()), exit_result.exception.code, [check_core.call_count, check_vendor.call_count, check_skill.call_count]

    def test_reuse_successful_nested_checks(self):
        vendor, skill = {'ok': True, 'verified_files': 9}, {'ok': True, 'checked': 12}
        core = {'ok': True, 'vendor_integrity': vendor, 'skill_validation': skill}
        result, code, calls = self.run_cli(core, vendor, skill)
        self.assertEqual(calls, [1, 0, 0])
        self.assertEqual(result, dict(ok=True, version='9.1.0', checks=dict(routing_and_paths={'ok': True}, vendor_integrity=vendor, skills=skill, core_integrity=core), errors=[]))
        self.assertEqual(code, 0)

    def test_failure_details_and_error_order_preserved(self):
        vendor, skill = {'ok': False, 'errors': ['license']}, {'ok': False, 'errors': ['frontmatter']}
        core = {'ok': False, 'vendor_integrity': vendor, 'skill_validation': skill, 'reason_codes': ['VENDOR_LOCK_MISMATCH', 'SKILL_VALIDATION_FAILED']}
        result, code, calls = self.run_cli(core, vendor, skill)
        self.assertEqual(calls, [1, 0, 0])
        self.assertEqual(result['errors'], ['vendor_integrity', 'skills', 'core_integrity'])
        self.assertEqual(result['checks']['vendor_integrity'], vendor)
        self.assertEqual(result['checks']['skills'], skill)
        self.assertEqual(result['checks']['core_integrity'], core)
        self.assertEqual(code, 2)

    def test_missing_manifest_still_runs_both_predicates(self):
        core = {'ok': False, 'reason_codes': ['CORE_MANIFEST_MISSING']}
        result, code, calls = self.run_cli(core, {'ok': False}, {'ok': False})
        self.assertEqual(calls, [1, 1, 1])
        self.assertEqual(result['errors'], ['vendor_integrity', 'skills', 'core_integrity'])
        self.assertEqual(code, 2)

    def test_skip_manifest_still_validates_vendor_and_skill(self):
        result, code, calls = self.run_cli(None, {'ok': True}, {'ok': False}, skip=True)
        self.assertEqual(calls, [0, 1, 1])
        self.assertNotIn('core_integrity', result['checks'])
        self.assertEqual(result['errors'], ['skills'])
        self.assertEqual(code, 2)

    def test_each_invocation_revalidates(self):
        for valid in (True, False):
            core = {'ok': valid, 'vendor_integrity': {'ok': valid}, 'skill_validation': {'ok': True}}
            result, code, calls = self.run_cli(core, {}, {})
            self.assertEqual(result['ok'], valid)
            self.assertEqual(calls, [1, 0, 0])
            self.assertEqual(code, 0 if valid else 2)


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(CompositionTests))
    print(json.dumps({'ok': result.wasSuccessful(), 'total': result.testsRun}))
    raise SystemExit(0 if result.wasSuccessful() else 2)
