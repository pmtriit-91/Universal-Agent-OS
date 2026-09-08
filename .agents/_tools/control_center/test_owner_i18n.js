// Behavioral presentation tests in an isolated VM; actual DOM/session proof uses browser smoke.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '../../control-center/app.js'), 'utf8').replace(/start\(\);\s*$/, '');
const results = [];
function check(id, fn) { try { fn(); results.push({id, passed:true}); } catch (e) { results.push({id, passed:false, error:e.message}); } }
function fixture(storage = new Map(), broken = false) {
  const nodes = [], ids = new Map(), requests = [];
  class Element {
    constructor() { this.dataset = {}; this.children = []; this.textContent = ''; this.disabled = true; this.checked = false; this.value = ''; this.classList = {add(){}, remove(){}, toggle(){}, contains(){return false;}}; nodes.push(this); }
    append(...children) { this.children.push(...children); }
    get firstChild() { return this.children[0]; }
    removeChild(child) { this.children.splice(this.children.indexOf(child), 1); }
    setAttribute(key, value) { this[key] = String(value); }
    querySelectorAll() { return []; }
    addEventListener() {}
  }
  const document = {documentElement:{lang:'en'}, createElement:()=>new Element(),
    querySelector:s=> { if (!ids.has(s)) ids.set(s,new Element()); return ids.get(s); },
    querySelectorAll:s=>s==='[data-ui]' ? nodes.filter(n=>n.dataset.ui) : s==='[data-language]' ? nodes.filter(n=>n.dataset.language) : []};
  const c = vm.createContext({document, URLSearchParams, location:{search:'',pathname:'/'}, history:{replaceState(){}},
    sessionStorage:{getItem:k=>{if(broken && k==='agent-os-language') throw Error('denied');return storage.get(k);},setItem:(k,v)=>{if(broken && k==='agent-os-language') throw Error('denied');storage.set(k,v);}},
    fetch:async (url, options)=>{requests.push({url,options});return {ok:true,json:async()=>({ok:true})};}});
  vm.runInContext(source,c);
  return {c,document,storage,requests,run:code=>vm.runInContext(code,c)};
}
const f = fixture();
check('fresh-session-visible-vietnamese',()=> { f.run('initializeLanguage()'); assert.equal(f.document.documentElement.lang,'vi'); assert.equal(f.run('uiNode("span", "Settings").textContent'),'Cài đặt'); });
check('vi-en-updates-existing-text',()=> { f.run('globalThis.label = uiNode("span", "Settings"); setLanguage("en")'); assert.equal(f.c.label.textContent,'Settings'); });
check('en-vi-updates-existing-text',()=> { f.run('setLanguage("vi")'); assert.equal(f.c.label.textContent,'Cài đặt'); });
check('same-session-reload-keeps-en',()=> { f.run('setLanguage("en")'); const next=fixture(f.storage);next.run('initializeLanguage()');assert.equal(next.document.documentElement.lang,'en'); });
check('new-session-resets-vi',()=> { const next=fixture();next.run('initializeLanguage()');assert.equal(next.document.documentElement.lang,'vi'); });
check('unsupported-language-falls-back-vi',()=> { const next=fixture(new Map([['agent-os-language','fr']]));next.run('initializeLanguage()');assert.equal(next.document.documentElement.lang,'vi'); });
check('storage-denied-still-renders',()=> { const next=fixture(new Map(),true);next.run('initializeLanguage(); setLanguage("en")');assert.equal(next.document.documentElement.lang,'en'); });
check('switch-preserves-review-input-confirmation-and-disabled-apply',()=> {
  f.run('state.settingsReview={plan_id:"exact-plan"}; globalThis.reviewBefore=state.settingsReview; query("#snapshot-bytes").value="2048"; query("#settings-confirm").checked=false; query("#settings-apply").disabled=true; setLanguage("vi")');
  assert.equal(f.run('state.settingsReview===reviewBefore && !query("#settings-confirm").checked && query("#settings-apply").disabled && query("#snapshot-bytes").value==="2048"'),true);
});
check('switch-preserves-confirmed-approval',()=> { f.run('query("#settings-confirm").checked=true;query("#settings-apply").disabled=false;setLanguage("en")');assert.equal(f.run('query("#settings-confirm").checked && !query("#settings-apply").disabled && state.settingsReview===reviewBefore'),true); });
check('input-invalidation-still-clears-approval',()=> { f.run('invalidateReviews()');assert.equal(f.run('state.settingsReview===null && !query("#settings-confirm").checked && query("#settings-apply").disabled'),true); });
check('canonical-values-never-localized-even-if-label-collides',()=> {
  f.run('globalThis.facts=node("div");line(facts,"Project","Settings");setLanguage("vi")');
  assert.equal(f.c.facts.children[0].children[0].textContent,'Dự án');assert.equal(f.c.facts.children[0].children[1].textContent,'Settings');
});
check('uncertainty-and-support-codes-exact-in-both-languages',()=> {
  for(const lang of ['vi','en']) {f.run(`setLanguage("${lang}")`);for(const code of ['UNKNOWN','STALE','MIXED','UNSUPPORTED_READ_ONLY_ADAPTER']) assert.equal(f.run(`node("span","${code}").textContent`),code);}
});
check('frontend-notice-retranslates-with-canonical-code',()=> {
  f.run('showNotice("Operation unavailable: {0}. Review again; for uncertain settings effects, check historical result without replay.", ["REVIEW_STALE"]);setLanguage("vi")');
  assert.match(f.document.querySelector('#notice').textContent,/Không thể/);assert.match(f.document.querySelector('#notice').textContent,/REVIEW_STALE/);
  f.run('setLanguage("en")');assert.match(f.document.querySelector('#notice').textContent,/Operation unavailable: REVIEW_STALE/);
});
check('language-only-writes-session-key-no-api',()=> {assert.equal(f.requests.length,0);assert.deepEqual([...f.storage.keys()],['agent-os-language']);});
check('untrusted-text-stays-text',()=> { f.run('globalThis.bad=node("span","<img src=x onerror=alert(1)>");setLanguage("vi")');assert.equal(f.c.bad.textContent,'<img src=x onerror=alert(1)>');assert.equal(f.c.bad.children.length,0); });
const result = {ok:results.every(r=>r.passed),total:results.length,results};
console.log(JSON.stringify(result,null,2)); process.exitCode=result.ok?0:2;
