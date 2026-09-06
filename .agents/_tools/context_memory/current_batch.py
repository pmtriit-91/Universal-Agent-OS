"""Invocation-local current-evidence batching with explicit invalidation guards."""
from __future__ import annotations
from contextlib import contextmanager, nullcontext, ExitStack
from contextvars import ContextVar
import hashlib
import os
import re
from pathlib import Path
from tempfile import TemporaryDirectory

_ACTIVE = ContextVar('context_current_evidence_batch', default=None)
MAX_INPUT_BYTES = 16 * 1024 * 1024


def digest(path):
    if path.is_symlink():
        raise ValueError('symlink is not a snapshot')
    if not path.exists():
        return None
    if not path.is_file() or path.stat().st_size > MAX_INPUT_BYTES:
        raise ValueError('unbounded snapshot input')
    with path.open('rb') as stream:
        value = stream.read(MAX_INPUT_BYTES + 1)
    if len(value) > MAX_INPUT_BYTES:
        raise ValueError('unbounded snapshot input')
    return (path.stat().st_mode, hashlib.sha256(value).hexdigest())


class CurrentBatch:
    def __init__(self, service):
        self.service = service
        self.clean = {}
        self.invalidated = False
        self.index_path = None
        self.git_dir = None
        # Restrict fast cleanliness reuse to ordinary local .git layouts.
        directory = service.project_root / '.git'
        if directory.is_dir() and not directory.is_symlink():
            self.git_dir = directory
        self.environment = self.environment_signature()
        self.config_paths = self.configuration_paths()
        self.initial = self.signature()

    @staticmethod
    def environment_signature():
        return tuple(sorted((k, v) for k, v in os.environ.items()
                            if k.startswith('GIT_') or k in ('HOME', 'XDG_CONFIG_HOME')))

    def configuration_paths(self):
        # Resolve active configuration origins once; never cache configuration values.
        # Includes, custom worktrees/storage and environment overrides use the old path.
        if self.git_dir is None or any(k.startswith('GIT_') and k != 'GIT_PAGER' for k, _ in self.environment):
            return None
        raw = self.service.git('config', '--null', '--list', '--show-origin')
        if raw is None:
            return None
        fields = raw.rstrip('\0').split('\0')
        if len(fields) % 2:
            return None
        paths = {Path.home()/'.gitconfig',
                 Path(os.environ.get('XDG_CONFIG_HOME', str(Path.home()/'.config')))/'git/config',
                 Path('/etc/gitconfig')}
        for origin, entry in zip(fields[::2], fields[1::2]):
            key = entry.split('\n', 1)[0].lower()
            if (not origin.startswith('file:') or key.startswith(('include', 'extensions.'))
                    or key in ('core.attributesfile', 'core.fsmonitor', 'core.worktree')):
                return None
            path = Path(origin[5:])
            paths.add(path if path.is_absolute() else self.service.project_root/path)
        return tuple(sorted(paths))

    def source_signature(self, path):
        parents = [path.parent, *path.parent.parents]
        parents = parents[:parents.index(self.service.project_root) + 1]
        return (digest(path), tuple(digest(p/'.gitattributes') for p in parents))

    def signature(self):
        if self.git_dir is None or self.config_paths is None or self.environment_signature() != self.environment:
            return None
        directory = self.git_dir
        try:
            for relative in ('refs/replace', 'reftable', 'commondir', 'objects/info/alternates'):
                candidate = directory/relative
                if candidate.exists() or candidate.is_symlink():
                    return None
            packed = directory/'packed-refs'
            if packed.exists() and (packed.stat().st_size > MAX_INPUT_BYTES or b'refs/replace/' in packed.read_bytes()):
                return None
            head = (directory/'HEAD').read_text().strip()
            ref = head[5:] if head.startswith('ref: ') else None
            if ref and (not ref.startswith('refs/') or '..' in Path(ref).parts):
                return None
            if ref and (directory/ref).exists():
                if re.fullmatch('[0-9a-f]{40}', (directory/ref).read_text().strip()) is None:
                    return None
            elif not ref and re.fullmatch('[0-9a-f]{40}', head) is None:
                return None
            paths = ['HEAD', 'index', 'config', 'packed-refs', 'shallow', 'info/grafts', 'info/attributes']
            if ref:
                paths.append(ref)
            attributes = [Path(os.environ.get('XDG_CONFIG_HOME', str(Path.home()/'.config')))/'git/attributes',
                          Path('/etc/gitattributes'), directory/'info/attributes']
            if any(p.exists() or p.is_symlink() for p in attributes):
                return None
            targets = [directory/p for p in paths] + list(self.config_paths)
            for target in [directory/p for p in paths]:
                if any(parent.is_symlink() for parent in target.parents):
                    return None
            return tuple((str(p), digest(p)) for p in targets)
        except (OSError, ValueError, UnicodeError):
            return None

    def current(self):
        current = self.signature()
        if self.initial is None or current != self.initial:
            self.invalidated = True
            return False
        return True

    def is_clean(self, relative, fallback):
        if not self.current():
            return False if self.initial is not None else fallback()
        try:
            path = self.service.evidence_path(relative)
            # Attribute conversion can depend on other worktree files. Do not reuse
            # a cleanliness verdict for such paths, including newly added attributes.
            before = self.source_signature(path)
            cached = self.clean.get(relative)
            if cached is not None:
                if cached[0] != before:
                    self.invalidated = True
                    return False
                return fallback() if any(value is not None for value in before[1]) else cached[1]
            result = fallback()
            if not self.current() or self.source_signature(path) != before:
                self.invalidated = True
                return False
            if len(self.clean) < 8192:
                self.clean[relative] = (before, result)
            return result
        except (OSError, ValueError):
            self.invalidated = True
            return False

    def finish(self):
        if self.initial is None:
            return True
        if not self.current():
            return False
        try:
            return not self.invalidated and all(self.source_signature(self.service.evidence_path(p)) == value[0] for p,value in self.clean.items())
        except (OSError, ValueError):
            return False


def active(service):
    current = _ACTIVE.get()
    return current if current is not None and current.service is service else None


@contextmanager
def traversal(service):
    from context_memory import evidence
    current = CurrentBatch(service)
    token = _ACTIVE.set(current)
    try:
        with ExitStack() as resources:
            try:
                temporary = resources.enter_context(TemporaryDirectory(prefix='context-index-'))
            except OSError:
                # Read-only validation must remain available without writable temp space.
                current.initial = None
                temporary = None
            if current.initial is not None:
                original = current.git_dir/'index'
                if original.exists():
                    target = Path(temporary)/'index'
                    try:
                        with original.open('rb') as source:
                            contents = source.read(MAX_INPUT_BYTES + 1)
                    except OSError:
                        contents = b''
                        current.invalidated = True
                    if len(contents) <= MAX_INPUT_BYTES and current.current():
                        try:
                            target.write_bytes(contents)
                            current.index_path = target
                        except OSError:
                            current.initial = None
                    else:
                        current.invalidated = True
            with evidence.deep_batch_reader(service) if current.initial is not None else nullcontext():
                yield current
    finally:
        _ACTIVE.reset(token)
