"""JSON adapter for one bounded unittest shard in the existing eval runner."""
import argparse
import contextlib
import importlib
import io
import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
SHARDS={'router':'test_router_eval','plan':'test_plan_diagnosis','memory':'test_memory_diagnosis',
        'recurrence':'test_recurrence','proposal':'test_proposal','faults':'test_fault_inputs'}


def run(shard):
    module=importlib.import_module('governed_learning.'+SHARDS[shard])
    suite=unittest.defaultTestLoader.loadTestsFromModule(module)
    if not 1<=suite.countTestCases()<=20:return {'ok':False,'reason_codes':['SHARD_CAPACITY_INVALID']}
    output=io.StringIO()
    with contextlib.redirect_stdout(output),contextlib.redirect_stderr(output):
        result=unittest.TextTestRunner(stream=output).run(suite)
    return {'ok':result.wasSuccessful(),'shard':shard,'total':result.testsRun,
            'passed':result.testsRun-len(result.failures)-len(result.errors)-len(result.skipped),
            'failed':[case.id() for case,_ in result.failures+result.errors],
            'skipped':len(result.skipped)}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--shard',required=True,choices=SHARDS)
    result=run(parser.parse_args().shard);print(json.dumps(result,sort_keys=True))
    raise SystemExit(0 if result['ok'] else 1)
