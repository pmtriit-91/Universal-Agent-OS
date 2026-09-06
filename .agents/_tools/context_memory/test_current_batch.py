"""Current traversal parity and same-invocation invalidation counterexamples."""
from copy import deepcopy
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(TOOLS))
import agent_os_context_memory as engine
from context_memory import current_batch, evidence


def main():
    cases=[]
    support=runpy.run_path(str(TOOLS/'test-context-memory.py'))
    with tempfile.TemporaryDirectory(prefix='aos19-current-batch-') as temporary:
        s=support['fixture'](Path(temporary));support['initialize'](s)
        p=s.plan_upsert(support['evidence_proposal']('valid-record','hot','guardrail','user-confirmed'))
        assert s.apply(p['plan']['plan_id'],True)['ok']
        manifest=s.document(engine.MANIFEST_REL,{})
        before=s._validate_manifest(manifest,verify_handoffs=False)
        after=s.validate_manifest(manifest,verify_handoffs=False)
        cases.append(('full-verdict-parity',before==after))
        original=evidence._git_path_is_clean;calls=[]
        def counted(service,path):
            calls.append(path);return original(service,path)
        evidence._git_path_is_clean=counted
        with current_batch.traversal(s) as batch:
            first=s.git_path_is_clean('README.md');second=s.git_path_is_clean('README.md')
            cases.append(('reuse-clean-only',first and second and calls==['README.md'] and batch.finish()))
        evidence._git_path_is_clean=original
        readme=s.project_root/'README.md';content=readme.read_bytes()
        with current_batch.traversal(s) as batch:
            assert s.git_path_is_clean('README.md')
            readme.write_bytes(b'changed')
            cases.append(('dirty-invocation',not s.git_path_is_clean('README.md') and not batch.finish()))
        readme.write_bytes(content)
        with current_batch.traversal(s) as batch:
            assert s.git_path_is_clean('README.md')
            index=s.project_root/'.git/index';raw=index.read_bytes();index.write_bytes(raw+b'x')
            cases.append(('index-invalidation',not s.git_path_is_clean('README.md') and not batch.finish()))
            index.write_bytes(raw)
        with current_batch.traversal(s) as batch:
            assert s.git_path_is_clean('README.md')
            subprocess.run(['git','commit','--allow-empty','-qm','next'],cwd=s.project_root,check=True)
            cases.append(('head-invalidation',not batch.finish()))
        reset=current_batch.active(s) is None
        with patch.object(current_batch, 'TemporaryDirectory', side_effect=PermissionError):
            with current_batch.traversal(s) as batch:
                fallback=batch.initial is None and evidence._reader_for(s) is None and s.git_path_is_clean('README.md')
        cases.append(('lifetime-reset-and-no-temp-fallback',reset and fallback and current_batch.active(s) is None))
        with current_batch.traversal(s):
            other=engine.ContextMemoryService(s.root)
            cases.append(('service-isolation',current_batch.active(other) is None))
        config=s.project_root/'.git/config';raw=config.read_bytes()
        with current_batch.traversal(s) as batch:
            assert batch.initial is not None
            config.write_bytes(raw+b'\n[user]\n\tname = changed\n')
            cases.append(('config-invalidation',not batch.finish()))
        config.write_bytes(raw)
        replacement=s.project_root/'.git/refs/replace'
        with current_batch.traversal(s) as batch:
            replacement.mkdir()
            cases.append(('replacement-invalidation',not batch.finish()))
        with current_batch.traversal(s) as batch:
            cases.append(('replacement-fallback',batch.initial is None and evidence._reader_for(s) is None
                          and s.git_path_is_clean('README.md')))
        replacement.rmdir()
        with current_batch.traversal(s) as batch:
            mode=readme.stat().st_mode
            assert s.git_path_is_clean('README.md')
            readme.chmod(mode ^ 0o100)
            cases.append(('mode-invalidation',not s.git_path_is_clean('README.md') and not batch.finish()))
        readme.chmod(mode)
        with current_batch.traversal(s) as batch:
            os.environ['GIT_NO_REPLACE_OBJECTS']='1'
            cases.append(('environment-invalidation',not batch.finish()))
        with current_batch.traversal(s) as batch:
            cases.append(('environment-fallback',batch.initial is None and evidence._reader_for(s) is None))
        del os.environ['GIT_NO_REPLACE_OBJECTS']
        attributes=s.project_root/'.gitattributes'
        with current_batch.traversal(s) as batch:
            assert s.git_path_is_clean('README.md')
            attributes.write_text('README.md -text\n')
            cases.append(('attributes-invalidation',not s.git_path_is_clean('README.md') and not batch.finish()))
        attributes.unlink()
        config.write_bytes(raw+b'\n[include]\n\tpath = absent-config\n')
        with current_batch.traversal(s) as batch:
            cases.append(('include-fallback',batch.initial is None and evidence._reader_for(s) is None))
        config.write_bytes(raw)
        index=s.project_root/'.git/index';index_before=index.read_bytes()
        readme.write_bytes(content)
        with current_batch.traversal(s) as batch:
            temporary_index=batch.index_path
            index_ok=s.git_path_is_clean('README.md') and index.read_bytes()==index_before
        cases.append(('temporary-index-isolation-cleanup',index_ok and temporary_index is not None
                      and not temporary_index.exists()))
        head_ref=s.project_root/'.git/refs/heads/main';head_bytes=head_ref.read_bytes()
        head_ref.write_text('ref: refs/heads/indirect\n')
        with current_batch.traversal(s) as batch:
            cases.append(('symbolic-ref-chain-fallback',batch.initial is None and evidence._reader_for(s) is None))
        head_ref.write_bytes(head_bytes)
        with current_batch.traversal(s) as batch:
            assert s.git_path_is_clean('README.md')
            readme.unlink();readme.symlink_to(s.project_root/'.git/HEAD')
            cases.append(('symlink-rejection',not s.git_path_is_clean('README.md') and not batch.finish()))
    result={'ok':all(v for _,v in cases),'total':len(cases),'cases':[{'id':k,'passed':v} for k,v in cases]}
    print(json.dumps(result,indent=2));return 0 if result['ok'] else 2


if __name__=='__main__':raise SystemExit(main())
