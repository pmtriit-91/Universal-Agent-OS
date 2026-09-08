#!/usr/bin/env python3
"""Session UI, refresh sequencing and actual launcher port contracts; no token logging."""
import json, subprocess, sys, signal, select
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
NODE=r'''
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const file=process.argv[1];
const prelude=fs.readFileSync(file,'utf8').split('const f = fixture();')[0];
const shared={require,URLSearchParams,__dirname:require('node:path').dirname(file),console};
vm.createContext(shared);vm.runInContext(prelude+';globalThis.make=fixture;',shared);
const results=[];
async function check(id,fn){try{await fn();results.push({id,passed:true});}catch(e){results.push({id,passed:false,error:e.message});}}
const orient={ok:true,project:{project_id:'fixture-project'},freshness:'FRESH',coherence:'COHERENCE_UNVERIFIED',known:true,recovery:{state:'NONE_OBSERVED'}};
function setup(){const f=shared.make();f.c.fetch=async(url,options)=>{f.requests.push({url,options});return {ok:true,status:200,json:async()=>url.includes('/orient')?orient:url.includes('/settings')?{ok:true,settings:[],locked_controls:[]}:{ok:true,operations:{}}};};return f;}
(async()=>{
await check('global-refresh-get-only-and-invalidates-before-await',async()=>{const f=setup();f.run('state.settingsReview={plan_id:"old"};query("#settings-confirm").checked=true;query("#settings-apply").disabled=false');const p=f.run('refreshDashboard()');assert.equal(f.run('state.settingsReview===null && !query("#settings-confirm").checked && query("#settings-apply").disabled'),true);await p;assert.deepEqual(Array.from(f.requests,r=>r.url).sort(),['/api/owner/orient','/api/owner/settings','/api/owner/support']);assert(f.requests.every(r=>!r.options.method));assert.equal(f.run('connection'),'CONNECTED_AUTHENTICATED');});
for(const code of ['AUTH_REQUIRED','SESSION_EXPIRED'])await check(code+'-not-domain-unknown',async()=>{const f=setup();await f.run('refreshDashboard()');f.c.fetch=async()=>({ok:false,status:code==='AUTH_REQUIRED'?401:403,json:async()=>({error:{code}})});await f.run('refreshDashboard()');assert.equal(f.run('connection'),code);assert.equal(f.run('state.orientation'),null);assert.equal(f.document.querySelector('#orient-cards').children.length,0);assert(f.document.querySelector('#settings-apply').disabled);assert(f.document.querySelector('#settings-result').disabled);assert.match(f.document.querySelector('#session-help').textContent,/dữ liệu dự án/);f.run('setLanguage("en")');assert.match(f.document.querySelector('#session-help').textContent,/Current project data could not be read/);assert.equal(f.document.querySelector('#health').textContent,code);});
await check('unreachable-is-connection-failure',async()=>{const f=setup();f.c.fetch=async()=>{throw Error('network')};await f.run('refreshDashboard()');assert.equal(f.run('connection'),'SERVER_UNREACHABLE');assert.equal(f.document.querySelector('#orient-cards').children.length,0);});
await check('auth-failure-wins-over-late-success',async()=>{const f=setup();let finish;f.c.fetch=async url=>url.includes('orient')?{ok:false,status:401,json:async()=>({error:{code:'AUTH_REQUIRED'}})}:{ok:true,status:200,json:()=>new Promise(resolve=>{setTimeout(()=>resolve({ok:true,settings:[],operations:{}}),5)})};await f.run('refreshDashboard()');assert.equal(f.run('connection'),'AUTH_REQUIRED');assert.equal(f.document.querySelector('#support-result').children.length,0);assert(f.document.querySelector('#recovery-review-button').disabled);});
await check('older-json-body-cannot-overwrite-new-refresh',async()=>{const f=setup();let release;f.c.fetch=async()=>({ok:true,status:200,json:()=>new Promise(r=>{release=r;})});const p=f.run('loadOrientation()').catch(e=>e.message);await new Promise(r=>setTimeout(r,0));f.run('observationGeneration++');release({...orient,project:{project_id:'old'}});assert.equal(await p,'OBSERVATION_SUPERSEDED');assert.equal(f.run('state.orientation'),null);});
await check('domain-unknown-does-not-mean-auth-failed',async()=>{const f=setup();f.c.fetch=async()=>({ok:true,status:200,json:async()=>({ok:false,freshness:'UNKNOWN',coherence:'INCOMPLETE'})});await f.run('refreshDashboard()');assert.equal(f.run('connection'),'CONNECTED_AUTHENTICATED');assert.equal(f.run('state.orientation.coherence'),'INCOMPLETE');});
await check('visible-explanation-refreshed-as-get',async()=>{const f=setup();f.document.querySelector('#explain').classList.contains=()=>true;f.document.querySelector('#explain-topic').value='settings';await f.run('refreshDashboard()');assert.equal(f.requests.length,4);assert(f.requests.some(r=>r.url==='/api/owner/explain?topic=settings'));});
console.log(JSON.stringify({ok:results.every(r=>r.passed),total:results.length,results}));})();
'''
def launcher_checks(results):
    """Exercise real canonical child processes; keep launch credentials in memory."""
    command = [sys.executable, str(ROOT/'.agents/_tools/agent_os_cli.py'), 'settings', 'serve']
    processes = []
    def launch(*args):
        child = subprocess.Popen(command + list(args), cwd=ROOT, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, text=True)
        processes.append(child)
        if not select.select([child.stdout], [], [], 10)[0]:
            raise AssertionError('launcher did not return within 10 seconds')
        return child, json.loads(child.stdout.readline())
    def stop(child):
        if child.poll() is None:
            child.send_signal(signal.SIGINT)
            try:
                child.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill(); child.communicate(timeout=5)
    def record(name, predicate):
        results.append({'id': name, 'passed': bool(predicate)})
    try:
        first, info = launch()
        # A foreign listener is a test precondition failure, never terminate it.
        if not info.get('ok'):
            raise AssertionError('default port unavailable before launcher test')
        record('canonical-default-port-bind-and-timeout',
               info['port'] == 8765 and info['bind'] == '127.0.0.1' and info['session_seconds'] == 1800)
        busy, rejected = launch()
        busy.wait(timeout=5)
        record('occupied-default-fails-without-fallback', busy.returncode == 2 and
               rejected.get('reason_codes') == ['LOCAL_PORT_UNAVAILABLE'] and rejected.get('port') == 8765)
        stop(first)
        second, restarted = launch()
        record('restart-reuses-port-and-rotates-credential', restarted.get('ok') and
               restarted['port'] == 8765 and restarted['url'] != info['url'])
        ephemeral, alternate = launch('--port', '0')
        record('explicit-zero-is-ephemeral', alternate.get('ok') and alternate['port'] not in (0, 8765))
        stop(ephemeral)
        explicit, selected = launch('--port', str(alternate['port']))
        record('explicit-port-is-preserved', selected.get('ok') and selected['port'] == alternate['port'])
    except Exception as error:
        # Exception payloads could contain stdout/credentials; report only the type.
        results.append({'id': 'launcher-preconditions-or-execution', 'passed': False, 'error_type': type(error).__name__})
    finally:
        for child in processes:
            stop(child)

def main():
    ran=subprocess.run(['node','-e',NODE,str(ROOT/'.agents/_tools/control_center/test_owner_i18n.js')],capture_output=True,text=True,timeout=20)
    if ran.returncode:raise RuntimeError(ran.stderr[:1000])
    result=json.loads(ran.stdout)
    launcher_checks(result['results'])
    result.update(ok=all(r['passed'] for r in result['results']), total=len(result['results']))
    print(json.dumps(result,indent=2));return 0 if result['ok'] else 2
if __name__=='__main__':raise SystemExit(main())
