#!/usr/bin/env python3
"""Genesis health composition rechecks source on every public invocation."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import agent_os_genesis_transactions as engine
from project_genesis.test_support import STAMP, fixture, write_json


class HealthTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='genesis-health-')
        self.addCleanup(self.temp.cleanup)
        self.root, self.source = fixture(Path(self.temp.name))
        write_json(self.root / 'project/genesis.json', self.source)
        self.service = engine.GenesisService(self.root)
        self.expected = engine.doctor(self.root)
        self.assertEqual(self.expected['state'], 'confirmed')
        projection = self.service.projection_document(self.expected, self.source, self.expected['source_sha256'], STAMP)
        write_json(self.service.projection, projection)

    def test_one_source_check_and_same_public_projection(self):
        expected_projection = self.service.projection_status()
        with patch.object(engine, 'doctor', wraps=engine.doctor) as doctor:
            result = self.service.health()
            doctor.assert_called_once_with(self.root.resolve())
        self.assertEqual(result, {'source': self.expected, 'projection': expected_projection})
        self.assertTrue(result['projection']['ok'])

    def test_second_invocation_catches_changed_evidence(self):
        with patch.object(engine, 'doctor', wraps=engine.doctor) as doctor:
            self.assertTrue(self.service.health()['projection']['ok'])
            (self.root.parent / 'README.md').write_text('changed')
            result = self.service.health()
            self.assertEqual(doctor.call_count, 2)
        self.assertEqual(result['source']['state'], 'stale')
        self.assertFalse(result['projection']['ok'])
        self.assertEqual(result['projection']['claims'], {})

    def test_missing_projection_keeps_reason_and_source(self):
        self.service.projection.unlink()
        result = self.service.health()
        self.assertEqual(result['source'], self.expected)
        self.assertEqual(result['projection']['reason_codes'], ['GENESIS_PROJECTION_MISSING'])
        self.assertEqual(result['projection'], self.service.projection_status())

    def test_tampered_projection_fails_closed(self):
        write_json(self.service.projection, {'claims': {'fake': True}})
        result = self.service.health()
        self.assertEqual(result['projection']['reason_codes'], ['GENESIS_PROJECTION_STALE'])
        self.assertFalse(result['projection']['ok'])
        self.assertEqual(result['projection']['claims'], {})

    def test_deleted_source_is_not_reused(self):
        self.assertTrue(self.service.health()['projection']['ok'])
        self.service.genesis.unlink()
        result = self.service.health()
        self.assertEqual(result['source']['state'], 'missing')
        self.assertFalse(result['projection']['ok'])
        self.assertEqual(result['projection']['claims'], {})


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(HealthTests))
    print(json.dumps({'ok': result.wasSuccessful(), 'total': result.testsRun}))
    raise SystemExit(0 if result.wasSuccessful() else 2)
