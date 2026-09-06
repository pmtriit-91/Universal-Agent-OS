"""POSIX direct-child accounting for isolated, single-worker benchmark scopes.

The declared synthetic operation graph contains the Python worker and direct Git
children only. Sum of lifetime RSS maxima is a conservative concurrent-RSS bound
for that graph, not a general descendant-tree or sampled-peak claim.
"""
from __future__ import annotations
import os
import subprocess
import sys
import time


class Resources:
    def __init__(self):
        self.created = set()
        self.intervals = {}
        self.reaped = {}
        self.supported = sys.platform in ('darwin', 'linux') and hasattr(os, 'wait4')

    def __enter__(self):
        if not self.supported:
            return self
        import resource
        self.resource = resource
        self.before = resource.getrusage(resource.RUSAGE_SELF)
        self.popen = subprocess.Popen
        self.waitpid = os.waitpid
        self.safe = getattr(subprocess, '_del_safe', None)
        self.safe_waitpid = self.safe.waitpid if self.safe else None
        # CPython 3.12+ poll binds waitpid independently from os.waitpid.
        def waitpid(pid, options):
            child, status, usage = os.wait4(pid, options)
            if child > 0:
                self.reaped[child] = usage
                if child in self.intervals:
                    self.intervals[child][1] = time.monotonic()
            return child, status
        def popen(*args, **kwargs):
            started = time.monotonic()
            child = self.popen(*args, **kwargs)
            self.created.add(child.pid)
            self.intervals[child.pid] = [started, None]
            return child
        os.waitpid = waitpid
        if self.safe:
            self.safe.waitpid = staticmethod(waitpid)
        subprocess.Popen = popen
        return self

    def __exit__(self, *_error):
        if not self.supported:
            return
        subprocess.Popen = self.popen
        os.waitpid = self.waitpid
        if self.safe:
            self.safe.waitpid = staticmethod(self.safe_waitpid)
        self.after = self.resource.getrusage(self.resource.RUSAGE_SELF)

    def result(self):
        if not self.supported:
            return {'complete': False, 'reason': 'WAIT4_ACCOUNTING_UNAVAILABLE'}
        children = [self.reaped[pid] for pid in self.created if pid in self.reaped]
        scale = 1 if sys.platform == 'darwin' else 1024
        complete = self.created <= self.reaped.keys()
        # Child lifetime RSS maxima summed only across overlapping conservative
        # creation-to-reap intervals remain an upper bound on simultaneous RSS.
        events = []
        for pid in self.created & self.reaped.keys():
            start, end = self.intervals[pid]
            if end is None:
                complete = False
                continue
            peak = self.reaped[pid].ru_maxrss * scale
            events.extend([(start, peak), (end, -peak)])
        active = child_upper = 0
        for _, delta in sorted(events, key=lambda item: (item[0], -item[1])):
            active += delta
            child_upper = max(child_upper, active)
        return {
            'complete': complete,
            'subprocesses': len(self.created), 'children_accounted': len(children),
            'rss_scope': 'worker-max-plus-overlapping-direct-child-lifetime-maxima',
            'self_peak_rss_bytes': self.after.ru_maxrss * scale,
            'rss_upper_bound_bytes': self.after.ru_maxrss * scale + child_upper,
            'cpu_seconds': (self.after.ru_utime + self.after.ru_stime - self.before.ru_utime
                            - self.before.ru_stime + sum(c.ru_utime + c.ru_stime for c in children)),
            'filesystem_input_ops': self.after.ru_inblock - self.before.ru_inblock + sum(c.ru_inblock for c in children),
            'filesystem_output_ops': self.after.ru_oublock - self.before.ru_oublock + sum(c.ru_oublock for c in children),
            'filesystem_scope': 'getrusage input/output operations; cache-dependent, not logical bytes',
        }
