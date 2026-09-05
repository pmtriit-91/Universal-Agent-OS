#!/usr/bin/env python3
"""Commit batch checks against real Git and bounded transport failures."""
from __future__ import annotations

import io
import hashlib
import subprocess
import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from context_memory import evidence, git_batch
from agent_os_context_memory import ContextMemoryService
from context_memory.test_evidence_batch import HangingProcess, Service, repository


class CommitBatchTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='aos-commit-batch-')
        self.root = Path(self.temporary.name) / 'repo'
        self.service, self.commit, self.payload = repository(self.root)
        self.addCleanup(self.temporary.cleanup)

    def git(self, *args, **kwargs):
        return subprocess.run(['git', *args], cwd=self.root, capture_output=True,
                              timeout=10, check=True, **kwargs).stdout.strip().decode()

    def legacy(self, commit):
        return evidence.commit_exists(self.service, commit)

    def test_real_git_type_peeling_and_process_count(self):
        self.git('tag', '-am', 'annotated', 'fixture-tag')
        tag = self.git('rev-parse', 'fixture-tag')
        blob = self.git('rev-parse', 'HEAD:evidence.bin')
        tree = self.git('rev-parse', 'HEAD^{tree}')
        objects = [self.commit, tag, blob, tree, '0'*40, self.commit]
        expected = [self.legacy(obj) for obj in objects]
        self.assertEqual(expected, [True, True, False, False, False, True])
        with patch.object(git_batch.subprocess, 'Popen', wraps=subprocess.Popen) as starts:
            with evidence.deep_batch_reader(self.service) as reader:
                self.assertEqual([evidence.commit_exists(self.service, obj) for obj in objects], expected)
            self.assertEqual(starts.call_count, 2)  # common-dir plus one batch
            self.assertIsNotNone(reader._commit_process.poll())

    def test_object_removal_is_not_cached(self):
        # A dangling, loose commit avoids modifying the reachable HEAD fixture.
        dangling = self.git('commit-tree', 'HEAD^{tree}', input=b'dangling\n')
        loose = self.root / '.git/objects' / dangling[:2] / dangling[2:]
        self.assertTrue(loose.is_file())
        saved = loose.read_bytes()
        with evidence.deep_batch_reader(self.service):
            self.assertTrue(evidence.commit_exists(self.service, dangling))
            loose.unlink()
            self.assertFalse(evidence.commit_exists(self.service, dangling))
            loose.write_bytes(saved)
            self.assertTrue(evidence.commit_exists(self.service, dangling))

    def test_successive_scope_and_service_isolation(self):
        other, other_commit, _ = repository(Path(self.temporary.name) / 'other')
        with evidence.deep_batch_reader(self.service) as first:
            self.assertTrue(evidence.commit_exists(self.service, self.commit))
            self.assertIsNone(evidence._reader_for(other))
            self.assertTrue(evidence.commit_exists(other, other_commit))
        with evidence.deep_batch_reader(self.service) as second:
            self.assertTrue(evidence.commit_exists(self.service, self.commit))
        self.assertIsNot(first._commit_process, second._commit_process)
        self.assertFalse(first.commit_exists(self.commit))

    def test_invalid_input_does_not_spawn(self):
        with patch.object(git_batch.subprocess, 'Popen') as starts:
            with git_batch.GitBatchObjectReader(self.service) as reader:
                for obj in ['HEAD', '--help', 'a'*40+'\n', 'f'*39]:
                    self.assertFalse(reader.commit_exists(obj))
            starts.assert_not_called()

    def test_timeout_kills_without_retry(self):
        process = HangingProcess()
        class SlowStream:
            def readline(self, _limit):
                time.sleep(.1)
                return b''
        process.stdout = SlowStream()
        with patch.object(git_batch.subprocess, 'Popen', return_value=process) as starts, \
             patch.object(git_batch, '_terminate_process_tree') as kill:
            reader = git_batch.GitBatchObjectReader(self.service, timeout_seconds=.01)
            reader._common_dir = self.root / '.git'
            self.assertFalse(reader.commit_exists(self.commit))
            self.assertFalse(reader.commit_exists(self.commit))
            starts.assert_called_once()
            kill.assert_called_once_with(process)

    def test_malformed_eof_and_io_error_fail_closed(self):
        for response in [b'', b'not-a-header\n', b'x'*256, b'a'*40+b' blob 2\n']:
            with self.subTest(response=response[:20]):
                process = HangingProcess()
                process.stdout = io.BytesIO(response)
                with patch.object(git_batch.subprocess, 'Popen', return_value=process) as starts, \
                     patch.object(git_batch, '_terminate_process_tree') as kill:
                    reader = git_batch.GitBatchObjectReader(self.service)
                    reader._common_dir = self.root / '.git'
                    self.assertFalse(reader.commit_exists(self.commit))
                    self.assertFalse(reader.commit_exists(self.commit))
                    starts.assert_called_once()
                    kill.assert_called_once_with(process)
        process = HangingProcess()
        process.stdout = io.BytesIO(); process.stdout.close()
        with patch.object(git_batch.subprocess, 'Popen', return_value=process), \
             patch.object(git_batch, '_terminate_process_tree') as kill:
            reader = git_batch.GitBatchObjectReader(self.service)
            reader._common_dir = self.root / '.git'
            self.assertFalse(reader.commit_exists(self.commit))
            kill.assert_called_once_with(process)

    def test_start_failure_is_not_retried(self):
        with patch.object(git_batch.subprocess, 'Popen', side_effect=OSError('fixture')) as starts:
            with git_batch.GitBatchObjectReader(self.service) as reader:
                reader._common_dir = self.root / '.git'
                self.assertFalse(reader.commit_exists(self.commit))
                self.assertFalse(reader.commit_exists(self.commit))
            starts.assert_called_once()

    def test_blob_and_commit_channels_remain_separate(self):
        with git_batch.GitBatchObjectReader(self.service) as reader:
            self.assertTrue(reader.commit_exists(self.commit))
            self.assertEqual(reader.blob_bytes(self.commit, 'evidence.bin'), self.payload)
            self.assertFalse(reader.commit_exists('0'*40))
            self.assertEqual(reader.blob_bytes(self.commit, 'evidence.bin'), self.payload)
        self.assertIsNotNone(reader._process.poll())
        self.assertIsNotNone(reader._commit_process.poll())

    def test_exception_closes_transport(self):
        with self.assertRaisesRegex(RuntimeError, 'fixture'):
            with evidence.deep_batch_reader(self.service) as reader:
                self.assertTrue(evidence.commit_exists(self.service, self.commit))
                raise RuntimeError('fixture')
        self.assertIsNone(evidence._reader_for(self.service))
        self.assertIsNotNone(reader._commit_process.poll())

    def test_blob_failure_does_not_poison_commit_predicate(self):
        with git_batch.GitBatchObjectReader(self.service, max_blob_bytes=3) as reader:
            self.assertIsNone(reader.blob_bytes(self.commit, 'evidence.bin'))
            self.assertTrue(reader.commit_exists(self.commit))

    def test_replacement_refs_changed_inside_traversal(self):
        replacement = self.root / '.git/refs/replace' / self.commit
        with evidence.deep_batch_reader(self.service):
            self.assertTrue(evidence.commit_exists(self.service, self.commit))
            replacement.parent.mkdir()
            replacement.write_text('0'*40+'\n')
            self.assertFalse(evidence.commit_exists(self.service, self.commit))
            replacement.unlink(); replacement.parent.rmdir()
            self.assertTrue(evidence.commit_exists(self.service, self.commit))

    def test_packed_and_custom_replacements_use_legacy(self):
        for relative, environment in [('refs/replace', {}), ('refs/custom', {'GIT_REPLACE_REF_BASE': 'refs/custom/'})]:
            with self.subTest(relative=relative), patch.dict(git_batch.os.environ, environment):
                self.git('update-ref', relative+'/'+self.commit, self.git('rev-parse', 'HEAD:evidence.bin'))
                self.git('pack-refs', '--all', '--prune')
                expected = self.legacy(self.commit)
                self.assertFalse(expected)
                with evidence.deep_batch_reader(self.service) as reader:
                    self.assertEqual(evidence.commit_exists(self.service, self.commit), expected)
                    self.assertIsNone(reader._commit_process)
                self.git('update-ref', '-d', relative+'/'+self.commit)

    def test_evidence_errors_and_dirty_current_file_match_legacy(self):
        service = ContextMemoryService(self.root / '.agents')
        ref = dict(path='evidence.bin', git_commit=self.commit,
                   sha256=hashlib.sha256(self.payload).hexdigest())
        (self.root / 'evidence.bin').write_bytes(b'dirty')
        expected = service.validate_git_evidence_ref(ref, require_current=True)
        self.assertEqual(expected[0]['code'], 'CONTEXT_EVIDENCE_UNCOMMITTED')
        with evidence.deep_batch_reader(service):
            self.assertEqual(service.validate_git_evidence_ref(ref, require_current=True), expected)
        ref['git_commit'] = '0'*40
        expected = service.validate_git_evidence_ref(ref, require_current=False)
        self.assertEqual(expected[0]['code'], 'CONTEXT_EVIDENCE_COMMIT_MISSING')
        with evidence.deep_batch_reader(service):
            self.assertEqual(service.validate_git_evidence_ref(ref, require_current=False), expected)

    def test_ref_change_during_exchange_rechecks_with_legacy(self):
        with evidence.deep_batch_reader(self.service) as reader:
            original = reader._replacement_free
            calls = 0
            def changed():
                nonlocal calls
                calls += 1
                if calls == 2:
                    p = self.root / '.git/refs/replace' / self.commit
                    p.parent.mkdir(); p.write_text('0'*40+'\n')
                return original()
            with patch.object(reader, '_replacement_free', side_effect=changed):
                self.assertFalse(evidence.commit_exists(self.service, self.commit))


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(CommitBatchTests))
    print(json.dumps({'ok': result.wasSuccessful(), 'total': result.testsRun}))
    raise SystemExit(0 if result.wasSuccessful() else 2)
