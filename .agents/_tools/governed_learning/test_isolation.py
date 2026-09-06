"""Run one ordinary-continuity fixture with learning imports denied everywhere."""
import argparse
import ast
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS=Path(__file__).resolve().parents[1]
CASES={
 'boot':('agent_os_lifecycle.py','doctor'),
 'task':('context_memory/test_task_ledger_v2_transition.py',),
 'authority':('multi_agent_orchestration/test_authority.py',),
 'recovery':('multi_agent_orchestration/test_recovery.py',),
 'release-rollback':('lifecycle/test_update_transaction_integration.py',),
}
GUARD='''import sys
class NoLearning:
    def find_spec(self, fullname, path=None, target=None):
        if fullname == 'governed_learning' or fullname.startswith('governed_learning.'):
            raise ImportError('LEARNING_DISABLED_FOR_ISOLATION')
sys.meta_path.insert(0, NoLearning())
'''


def topology():
    inspected=0
    for path in TOOLS.rglob('*.py'):
        if 'governed_learning' in path.parts or path.name.startswith('test_'):continue
        tree=ast.parse(path.read_text());inspected+=1
        for node in ast.walk(tree):
            names=[]
            if isinstance(node,ast.Import):names=[x.name for x in node.names]
            elif isinstance(node,ast.ImportFrom):names=[node.module or '']
            if any(n=='governed_learning' or n.startswith('governed_learning.') for n in names):
                return {'ok':False,'case':'topology','reason':'ORDINARY_INBOUND_DEPENDENCY'}
    return {'ok':True,'case':'topology','runtime_modules_inspected':inspected}


def run(case):
    if case=='topology':return topology()
    with tempfile.TemporaryDirectory(prefix='learning-isolation-') as name:
        guard=Path(name);(guard/'sitecustomize.py').write_text(GUARD)
        env=dict(os.environ,PYTHONPATH=str(guard)+os.pathsep+str(TOOLS),PYTHONDONTWRITEBYTECODE='1')
        probe=subprocess.run([sys.executable,'-B','-c','import governed_learning'],env=env,capture_output=True,timeout=10)
        if probe.returncode==0 or b'LEARNING_DISABLED_FOR_ISOLATION' not in probe.stderr:
            return {'ok':False,'case':case,'reason':'FAULT_NOT_INJECTED'}
        # Child fixtures inherit the import guard through PYTHONPATH.
        args=CASES[case]
        command=[sys.executable,'-B',str(TOOLS/args[0]),*args[1:]]
        result=subprocess.run(command,env=env,cwd=TOOLS.parent.parent,capture_output=True,timeout=110)
        if result.returncode:
            return {'ok':False,'case':case,'exit_code':result.returncode,
                    'diagnostic_sha256':hashlib.sha256(result.stdout+result.stderr).hexdigest()}
        evidence=json.loads(result.stdout)
        return {'ok':evidence.get('ok') is True,'case':case,'import_fault_witnessed':True,
                'nested_cases':evidence.get('total'),'state':evidence.get('state'),
                'evidence_sha256':hashlib.sha256(result.stdout).hexdigest()}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case',required=True,choices=[*CASES,'topology'])
    args=parser.parse_args()
    result=run(args.case);print(json.dumps(result,sort_keys=True))
    raise SystemExit(0 if result['ok'] else 1)
