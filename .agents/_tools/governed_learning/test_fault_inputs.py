"""Fault, privacy and read-only integration at actual public entry points."""
import hashlib,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from governed_learning import router_eval as ev,memory_diagnosis as md,plan_diagnosis as pd
from governed_learning.inputs import EvidenceError,committed_bytes


class FaultTests(unittest.TestCase):
    def test_missing_analytical_input(self):
        with patch.object(ev,'read_bounded',side_effect=FileNotFoundError('PRIVATE_CANARY')):
            x=ev.run();self.assertFalse(x['ok']);self.assertNotIn('PRIVATE_CANARY',json.dumps(x))
    def test_corrupt_input(self):
        with patch.object(ev,'read_bounded',return_value=b'PRIVATE_CANARY'):
            x=ev.run();self.assertFalse(x['ok']);self.assertNotIn('PRIVATE_CANARY',json.dumps(x))
    def test_stale_input(self):
        with patch.object(ev,'REGISTRY_SHA256','0'*64):
            self.assertEqual(ev.run()['reason_codes'],['ORACLE_BASIS_CHANGED'])
    def test_read_only_tree(self):
        root=ev.AGENT_ROOT
        def inventory():
            return {str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest()
                    for part in ('project','routing','_tools/governed_learning') for p in (root/part).rglob('*')
                    if p.is_file() and '__pycache__' not in p.parts}
        before=inventory();self.assertTrue(ev.run()['ok']);self.assertEqual(inventory(),before)
    def test_live_memory_snapshot(self):
        rel='.agents/project/context/hot.json';path=ev.AGENT_ROOT.parent/rel
        result=md.run(ev.AGENT_ROOT.parent,rel,hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertTrue(result['ok']);self.assertEqual(result['memory_usage'],'UNKNOWN')
        self.assertNotIn('summary',result);self.assertNotIn(str(ev.AGENT_ROOT),json.dumps(result))
    def test_unsafe_source_is_not_read(self):
        with patch.object(md,'read_subject',side_effect=EvidenceError('SUBJECT_PATH_REJECTED')):
            x=md.run(Path('.'),'../../PRIVATE_CANARY','0'*64)
            self.assertFalse(x['ok']);self.assertNotIn('PRIVATE_CANARY',json.dumps(x))
    def test_parent_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);(root/'actual').mkdir();(root/'actual/file').write_text('PRIVATE_CANARY')
            (root/'alias').symlink_to(root/'actual',target_is_directory=True)
            with self.assertRaises(EvidenceError):committed_bytes(root,'alias/file')
    def test_assume_unchanged_not_trusted(self):
        with tempfile.TemporaryDirectory() as name:
            root=Path(name);path=root/'file';path.write_text('committed')
            def git(*args):subprocess.run(['git','-C',name,*args],check=True,capture_output=True)
            git('init');git('add','.');git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-m','fixture')
            git('update-index','--assume-unchanged','file');path.write_text('PRIVATE_CANARY')
            with self.assertRaises(EvidenceError):committed_bytes(root,'file')


if __name__=='__main__':unittest.main()
