#!/usr/bin/env python3
"""Session UI, refresh sequencing and actual launcher port contracts; no token logging."""
import argparse, json, subprocess, sys, signal, select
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

HUMAN = NODE.split('(async()=>{')[0] + r"""
const healthy={...orient,phase:{state:'PROJECT_DECLARED'},coherence:'COHERENT',status_basis:'DURABLE_LAST_KNOWN',process_liveness:'UNKNOWN',tasks:[]};
const content=e=>[e.textContent,...e.children.map(content)].join(' ');
function render(f,data){f.c.observed=data;f.run('renderHumanOverview(observed)');return content(f.document.querySelector('#owner-summary'));}
(async()=>{
await check('stale-and-unverified-never-good',()=>{const f=setup();assert.match(render(f,{...healthy,freshness:'STALE',coherence:'COHERENCE_UNVERIFIED'}),/Cần chú ý/);assert.doesNotMatch(content(f.document.querySelector('#owner-summary')),/✓ Ổn/);});
await check('unknown-mixed-incomplete-and-unsupported-conservative',()=>{const f=setup();for(const d of [{freshness:'UNKNOWN'},{coherence:'MIXED'},{coherence:'INCOMPLETE'},{coherence:'COHERENCE_UNVERIFIED'},{phase:{state:'UNKNOWN'}},{freshness:'UNSUPPORTED'}])assert.doesNotMatch(render(f,{...healthy,...d}),/✓ Ổn/);});
await check('work-and-decision-status-evidence-priority',()=>{const f=setup();f.c.observed={...healthy,tasks:[{status:'blocked'}]};assert.equal(f.run('humanStatus(observed)[1]'),'warn');f.c.observed={...healthy,recovery:{state:'REVIEW_REQUIRED',plan_id:'valid'}};assert.equal(f.run('humanStatus(observed)[1]'),'decision');});
await check('durable-work-is-not-live-and-no-free-text-leak',()=>{const f=setup();render(f,{...healthy,tasks:[{id:'task-a',status:'active',owner:'codex',title:'PRIVATE-FREE-TEXT'}]});const t=content(f.document.querySelector('#work-summary'));assert.match(t,/Được ghi nhận đang thực hiện/);assert.match(t,/Chưa xác minh agent còn đang chạy/);assert.match(t,/codex/);assert.doesNotMatch(t,/PRIVATE-FREE-TEXT/);});
await check('no-recovery-candidate-hides-controls',async()=>{const f=setup();await f.run('refreshDashboard()');assert(f.document.querySelector('#recovery-controls').hidden);assert.match(content(f.document.querySelector('#recovery-human')),/Không phát hiện sự cố/);});
await check('healthy-connection-compact-canonical-secondary',()=>{const f=setup();f.run('showConnection("CONNECTED_AUTHENTICATED")');assert.equal(f.document.querySelector('#session-code').textContent,'CONNECTED_AUTHENTICATED');assert.equal(f.document.querySelector('#session-state').textContent,'✓ Đã kết nối');assert(f.document.querySelector('#session-help').hidden);});
await check('session-failure-survives-language-switch',()=>{const f=setup();render(f,healthy);f.run('failSession("AUTH_REQUIRED");setLanguage("en")');assert.equal(f.document.querySelector('#health').textContent,'AUTH_REQUIRED');assert.equal(f.document.querySelector('#owner-summary').children.length,0);assert.equal(f.document.querySelector('#work-summary').children.length,0);assert.match(f.document.querySelector('#recovery-human').textContent,/unavailable because session/);assert(f.document.querySelector('#settings-apply').disabled);assert(!f.document.querySelector('#session-help').hidden);});
await check('ordinary-refresh-no-false-invalidation-warning',async()=>{const f=setup();await f.run('refreshDashboard()');assert.equal(f.document.querySelector('#refresh-help').textContent,'Đã cập nhật trạng thái mới nhất.');f.run('setLanguage("en")');assert.equal(f.document.querySelector('#refresh-help').textContent,'Current status refreshed.');});
await check('actual-review-refresh-invalidates-and-explains',async()=>{const f=setup();f.run('state.settingsReview={plan_id:"prior"};query("#settings-confirm").checked=true');await f.run('refreshDashboard()');assert.equal(f.run('state.settingsReview'),null);assert(!f.document.querySelector('#settings-confirm').checked);assert.match(f.document.querySelector('#refresh-help').textContent,/Bản xem xét cũ không còn hiệu lực/);assert(f.requests.every(r=>!r.options.method));});
await check('human-units-keep-exact-settings-review-payload',async()=>{const f=setup();f.run('state.settings={ok:true,settings:[{field:"budgets.max_snapshot_bytes",value:10485760},{field:"budgets.plan_expiry_seconds",value:900}]};query("#snapshot-bytes").value="10485760";query("#expiry-seconds").value="960";renderHumanSettings()');const t=content(f.document.querySelector('#settings-human'));assert.match(t,/10 MiB/);assert.match(t,/16 phút/);assert.match(t,/không gia hạn phiên trình duyệt/);f.c.fetch=async(url,options)=>{f.requests.push({url,options});return {ok:true,status:200,json:async()=>({review:{transaction_domain:'settings',effects:[]}})}};f.c.event={preventDefault(){}};await f.run('createSettingsReview(event)');assert.deepEqual(JSON.parse(f.requests[0].options.body),{changes:{'budgets.plan_expiry_seconds':960}});});
await check('decisions-four-human-sections-exact-secondary-truth',async()=>{const f=setup();f.c.explanation={topic:'context',temporality:'CURRENT_OBSERVATION',verdict:'AVAILABLE',coherence:'COHERENCE_UNVERIFIED',reason_codes:['CONTEXT_STALE'],next_safe_action:'INSPECT_CONTEXT_AUTHORITY',source_refs:[]};f.run('renderExplanation(explanation)');const e=f.document.querySelector('#explain-result'),t=content(e);for(const heading of ['Điều gì đang xảy ra?','Vì sao?','Điều này ảnh hưởng gì?','Bạn nên làm gì tiếp theo?'])assert(t.includes(heading));const detail=e.children[4];assert(content(detail).includes('CONTEXT_STALE'));assert(content(detail).includes('CURRENT_OBSERVATION'));assert(t.includes('chưa đủ mới'));f.document.querySelector('#explain-topic').value='settings';f.c.fetch=async()=>({ok:false,status:422,json:async()=>({ok:false,reason_codes:['SETTINGS_OBSERVATION_UNAVAILABLE']})});await f.run('loadExplanation()');assert(content(f.document.querySelector('#explain-result')).includes('Điều gì đang xảy ra?'));assert(content(f.document.querySelector('#explain-result')).includes('SETTINGS_OBSERVATION_UNAVAILABLE'));assert.equal(f.run('connection'),'CONNECTING');});
await check('new-copy-localized-in-both-languages-codes-unchanged',()=>{const f=setup();render(f,healthy);f.run('setLanguage("en")');assert.match(content(f.document.querySelector('#owner-summary')),/Overall status/);f.run('setLanguage("vi")');assert.match(content(f.document.querySelector('#owner-summary')),/Tình trạng chung/);assert.equal(f.c.observed.coherence,'COHERENT');for(const key of ['Work','Decisions','System information','Advanced: edit exact values','Current status refreshed.','What is happening?']){f.c.key=key;assert.notEqual(f.run('VI[key]'),key);assert.equal(typeof f.run('VI[key]'),'string');}});
await check('human-reads-do-not-mutate-canonical-payload-or-call-api',()=>{const f=setup();const d={...healthy,tasks:[{id:'bounded',status:'active',owner:'codex'}]},before=JSON.stringify(d);render(f,d);assert.equal(JSON.stringify(d),before);assert.equal(f.requests.length,0);assert.equal(f.storage.size,0);});
await check('recovery-review-human-outcome-keeps-exact-target',()=>{const f=setup();f.c.review={transaction_domain:'context-recovery',plan_id:'exact',expected_outcome:'rolled-back',target_state:[{path:'project/context/hot.json',sha256:'abc',result_sha256:'def'}]};const before=JSON.stringify(f.c.review);f.run('renderReview(query("#recovery-review"),review)');const t=content(f.document.querySelector('#recovery-review'));assert.match(t,/trạng thái trước thao tác bị gián đoạn/);for(const code of ['rolled-back','project/context/hot.json','abc','def'])assert(t.includes(code));assert.equal(JSON.stringify(f.c.review),before);assert(f.document.querySelector('#recovery-apply').disabled);});
console.log(JSON.stringify({ok:results.every(r=>r.passed),total:results.length,results}));})();
"""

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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--suite', choices=['session', 'human', 'launcher'], default='session')
    suite = parser.parse_args().suite
    if suite == 'launcher':
        result = {'results': []}
        launcher_checks(result['results'])
    else:
        ran=subprocess.run(['node','-e',HUMAN if suite == 'human' else NODE,str(ROOT/'.agents/_tools/control_center/test_owner_i18n.js')],capture_output=True,text=True,timeout=20)
        if ran.returncode:raise RuntimeError(ran.stderr[:1000])
        result=json.loads(ran.stdout)
    result.update(ok=all(r['passed'] for r in result['results']), total=len(result['results']))
    print(json.dumps(result,indent=2));return 0 if result['ok'] else 2
if __name__=='__main__':raise SystemExit(main())
