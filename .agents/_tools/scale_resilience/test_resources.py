"""Real subprocess accounting, resource ceilings, and restoration counterexamples."""
import json
import os
import subprocess
import sys
import time
from unittest.mock import patch
from resources import Resources


def main():
    checks = []
    original = (subprocess.Popen, os.waitpid)
    with Resources() as meter:
        subprocess.run([sys.executable, '-c', 'x=bytearray(32*1024*1024)'], check=True)
    first = meter.result()
    checks.append(('real-child-memory', first['complete'] and first['children_accounted'] == 1
                   and first['rss_upper_bound_bytes'] >= 32*1024*1024))
    with Resources() as meter:
        child = subprocess.Popen([sys.executable, '-c', 'pass'])
        while child.poll() is None:
            time.sleep(.01)
    checks.append(('poll-accounting', meter.result()['children_accounted'] == 1))
    with Resources() as meter:
        child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(5)'])
        child.terminate(); child.wait()
    checks.append(('termination-accounting', meter.result()['complete']))
    with Resources() as meter:
        child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(5)'])
    checks.append(('unreaped-incomplete', not meter.result()['complete']))
    child.terminate(); child.wait()
    try:
        with Resources():
            raise ValueError('test')
    except ValueError:
        pass
    checks.append(('exception-restoration', original == (subprocess.Popen, os.waitpid)))
    with patch('resources.sys.platform', 'unsupported'):
        with Resources() as meter:
            pass
        checks.append(('unsupported-incomplete', meter.result()['complete'] is False))
    with Resources() as meter:
        children = [subprocess.Popen([sys.executable, '-c',
                    'import time; x=bytearray(24*1024*1024); time.sleep(.2)']) for _ in range(2)]
        for child in children:
            child.wait()
    result = meter.result()
    checks.append(('concurrent-memory-bound', result['complete'] and result['children_accounted'] == 2
                   and result['rss_upper_bound_bytes'] - result['self_peak_rss_bytes'] >= 48*1024*1024))
    checks.append(('filesystem-cpu-counters', all(result[k] >= 0 for k in
                   ('filesystem_input_ops', 'filesystem_output_ops', 'cpu_seconds'))))
    print(json.dumps({'ok': all(v for _,v in checks), 'total':len(checks), 'cases':checks}))
    return 0 if all(v for _,v in checks) else 2


if __name__ == '__main__':
    raise SystemExit(main())
