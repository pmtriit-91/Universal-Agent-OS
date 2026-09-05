"""Bounded explicit Git-evidence reads; no collection or persistence."""
import hashlib
import json
import re
import subprocess
from pathlib import Path, PurePosixPath

LIMIT = 131072
SUBJECTS = {'plan': r'\.agents/project/reasoning/receipts/plan-[0-9a-f]{24}\.json',
            'memory': r'\.agents/project/context/(hot|warm|cold)\.json'}


class EvidenceError(ValueError):
    pass


def sha(data):
    return hashlib.sha256(data).hexdigest()


def safe_file(root, relative):
    if not isinstance(relative, str) or '\\' in relative or any(ord(c) < 32 for c in relative):
        raise EvidenceError('PATH_REJECTED')
    parts = PurePosixPath(relative)
    if parts.is_absolute() or parts.as_posix() != relative or '..' in parts.parts or '.git' in parts.parts:
        raise EvidenceError('PATH_REJECTED')
    path = Path(root).resolve()
    for part in parts.parts:
        path = path / part
        if path.is_symlink():
            raise EvidenceError('PATH_REJECTED')
    if not path.is_file():
        raise EvidenceError('EVIDENCE_MISSING')
    with path.open('rb') as stream:
        data = stream.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise EvidenceError('EVIDENCE_TOO_LARGE')
    return data


def git(root, *args, input_data=None):
    result = subprocess.run(['git', '-C', str(root), *args], capture_output=True, timeout=10, input=input_data)
    if result.returncode:
        raise EvidenceError('EVIDENCE_NOT_COMMITTED_CLEAN')
    return result.stdout.decode().strip()


def committed_bytes(root, relative):
    data = safe_file(root, relative)
    git(root, 'ls-files', '--error-unmatch', '--', relative)
    git(root, 'diff', '--quiet', 'HEAD', '--', relative)
    head = git(root, 'rev-parse', 'HEAD')
    if git(root, 'hash-object', '--stdin', input_data=data) != git(root, 'rev-parse', head + ':' + relative):
        raise EvidenceError('EVIDENCE_NOT_COMMITTED_CLEAN')
    if safe_file(root, relative) != data:
        raise EvidenceError('EVIDENCE_CHANGED')
    return data, head


def read_subject(root, relative, expected_hash, kind):
    if kind not in SUBJECTS or not isinstance(relative, str) or not re.fullmatch(SUBJECTS[kind], relative):
        raise EvidenceError('SUBJECT_PATH_REJECTED')
    data, head = committed_bytes(root, relative)
    if not isinstance(expected_hash, str) or not re.fullmatch('[0-9a-f]{64}', expected_hash) or sha(data) != expected_hash:
        raise EvidenceError('EVIDENCE_HASH_MISMATCH')
    value = json.loads(data)
    binding = json.loads(safe_file(root, '.agents/project/project-binding.json'))
    if not isinstance(value, dict) or value.get('project_id') != binding.get('project_id'):
        raise EvidenceError('PROJECT_MISMATCH')
    if kind == 'plan' and Path(relative).stem != value.get('receipt_id'):
        raise EvidenceError('SUBJECT_ID_MISMATCH')
    return value, {'source_sha256': sha(data), 'git_head': head, 'evidence_binding': 'COMMITTED_CURRENT_BYTES'}
