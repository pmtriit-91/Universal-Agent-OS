"""Project-bound, on-demand Mission Control. No writes, caches or new authority."""
from __future__ import annotations
import json
from pathlib import PurePosixPath
import re
from control_center.observation import ReadWindow, observe, sha
from control_center.read_projection import token, bounded
from control_center.mission_text import text, sections, field, block, items, status, links, phase_sections

MAX_DOC=192*1024
MAX_STAGES=50


def local_link(base, value):
    if '#' in value:value=value.split('#')[0]
    if not value or value.startswith(('/', '\\')) or ':' in value or '\\' in value:return None
    parts=[]
    for part in (PurePosixPath(base).parent/PurePosixPath(value)).parts:
        if part=='..':
            if not parts:return None
            parts.pop()
        elif part!='.':parts.append(part)
    result='/'.join(parts)
    return result if result.startswith('docs/') and result.endswith('.md') else None


class Sources:
    def __init__(self, root):self.window=ReadWindow(root); self.unavailable=[]
    def doc(self,path):
        raw=self.window.read(path)
        if raw is None:self.unavailable.append(path);return ''
        if len(raw)>MAX_DOC:raise ValueError('document budget exceeded')
        return raw.decode('utf8')
    def json(self,path):
        raw=self.window.read(path)
        return json.loads(raw) if raw else {}


def stage_records(roadmap):
    result=[]
    for index,(heading,body) in enumerate(phase_sections(roadmap)):
        # IDs are local opaque selectors; titles never authorize filesystem access.
        name=re.split(r'\s+[—–]\s+',heading,maxsplit=1)
        title=text(name[-1],110)
        if not title:continue
        declaration=field(body,['Trạng thái','Trạng thái phase','Status'])
        if not declaration:
            leading=body.strip().split('\n\n')[0]
            declaration=leading if re.match(r'^(?:Trạng thái|Status)\b',leading) else None
        state=status(declaration)
        paths={}
        for label,href in links(body):
            path=local_link('docs/roadmap.md',href)
            if not path:continue
            if path.endswith('/phase-charter.md'):paths['charter']=path
            if path.endswith('/team-lead-final-acceptance.md'):paths['decision']=path
        result.append({'id':str(index),'key':name[0].strip(),'title':title,'state':state,
                       'purpose':text(field(body,['Mục đích','Purpose','PHASE ESSENCE']) or ''),
                       'outcomes':items(body,['Kết quả','Expected outcomes','Outcomes','HUMAN OUTCOME']),
                       'work':items(body,['Công việc','Work','Plan','Kế hoạch']),
                       'exit':items(body,['Exit gate','Exit conditions','Điều kiện hoàn tất']),
                       '_body':body,'_paths':paths})
    return result


def current_block(document):
    # Current-status owns this leading current initiative, never scan history for next.
    body=next((b for h,b in sections(document,2) if h.casefold() in {'trạng thái hiện tại đã verify','current status','current verified status'}),'')
    match=re.search(r'(?ms)^- \*\*(.+?)\*\*(.*?)(?=\n- \*\*|\Z)',body)
    if match:return match.group(1),match.group(0)
    return '',body[:2400]


def gate_info(body):
    raw=field(body,['Bước tiếp theo','Next action','Next canonical action','Tiếp theo'])
    if raw is None:
        m=re.search(r'(?is)(?:Bước tiếp theo|Next canonical action)\s*:\s*(.{1,450}?)(?:\n\n|$)',body)
        raw=m.group(1).split('. ')[0] if m else None
    if raw:raw=re.split(r'(?i)\.\s|;\s|\n\n',raw)[0]
    owner=None
    if raw:
        parties=[label for pattern,label in [(r'\bTeam Lead\b','team-lead'),(r'\bOwner\b|chủ dự án','owner'),(r'\bReviewer\b','reviewer'),(r'\bExternal\b|bên ngoài','external'),(r'\bCodex\b|\bagent\b','agent')] if re.search(pattern,raw,re.I)]
        owner=parties[0] if len(parties)==1 else 'team-lead-and-owner' if set(parties)=={'team-lead','owner'} else None
    labels=['Owner action','Owner decision','Quyết định của Owner','Quyết định của chủ dự án']
    declarations=re.findall(r'(?im)^\s*(?:\*\*)?(?:'+'|'.join(re.escape(v) for v in labels)+r')(?:\*\*)?\s*:\s*([^\n]+)',body)
    values=[]
    for declaration in declarations:
        if re.match(r'(?i)\s*(?:NO\b|NONE\b|không\b)',declaration):values.append('no')
        elif re.match(r'(?i)\s*(?:YES\b|PENDING\b|có\b|cần\b)',declaration):values.append('yes')
        else:values.append('unknown')
    action=values[0] if values and len(set(values))==1 else 'unknown'
    decision=declarations[0] if declarations and len(set(values))==1 else None
    return {'next':text(raw or ''),'waiting_on':owner,'owner_action':action,'decision':text(decision or '')}


def mission(genesis,project_id,sources):
    try:return confirmed_mission(genesis,project_id,sources)
    except (ValueError,TypeError,KeyError,AttributeError):return None


def confirmed_mission(genesis,project_id,sources):
    if genesis.get('project_id')!=project_id:return None
    claims=genesis.get('claims',{}).get('desired_outcome',[])
    if not isinstance(claims,list) or len(claims)>20:return None
    superseded={v for c in claims if isinstance(c,dict) for v in c.get('supersedes',[])}
    active=[c for c in claims if isinstance(c,dict) and c.get('claim_id') not in superseded and c.get('confidence')=='confirmed' and c.get('confirmation')]
    if len(active)!=1:return None
    from agent_os_genesis import claim_basis_hash, confirmation_receipt_errors, confirmation_ref
    claim=active[0]; confirmation=claim['confirmation']
    if confirmation.get('receipt_ref')!=confirmation_ref(str(confirmation.get('event_id',''))):return None
    receipt=sources.json(confirmation['receipt_ref'])
    basis=claim_basis_hash(genesis,'desired_outcome',claim)
    if confirmation_receipt_errors(receipt) or basis!=confirmation.get('basis_sha256'):return None
    if sha(sources.window.read(confirmation['receipt_ref']))!=confirmation.get('receipt_sha256'):return None
    if receipt['project_id']!=project_id or receipt['document_id']!=genesis['document_id'] or receipt['issued_for_revision']>genesis['revision']:return None
    if {'slot':'desired_outcome','claim_id':claim['claim_id'],'basis_sha256':basis} not in receipt['claim_bindings']:return None
    return text(claim.get('value',{}).get('outcome'))


def detail(sources,stage):
    paths=stage['_paths']; charter=sources.doc(paths['charter']) if 'charter' in paths else ''
    decision=sources.doc(paths['decision']) if 'decision' in paths else ''
    # Both files must remain under the same phase directory, never follow arbitrary refs.
    if paths.get('charter') and paths.get('decision') and PurePosixPath(paths['charter']).parent!=PurePosixPath(paths['decision']).parent.parent:
        raise ValueError('cross-phase decision')
    declared=status(field(charter,['Trạng thái','Trạng thái phase','Status']))
    if declared!='unknown' and stage['state']!='unknown' and declared!=stage['state']:stage['state']='ambiguous'
    plans=[]
    for label,href in links(charter):
        path=local_link(paths['charter'],href)
        if path and '/analysis/' in path and path.endswith(('execution-plan.md','plan.md','checklist.md')) and path.startswith(str(PurePosixPath(paths['charter']).parent)+'/'):
            plan=sources.doc(path);plans=items(plan,['Plan','Kế hoạch','Work','Công việc']);break
    graph=block(charter,['Execution graph, review và stop','Execution graph','Execution plan','Kế hoạch'])
    graph=graph.strip().split('\n\n')[0]
    exact=[]
    if '→' in graph:
        for part in graph.split('→')[:16]:
            m=re.match(r'\s*([A-Z]+\d+)\s+(.+)',part,re.S)
            if m and (title:=text(m.group(2).split('. ')[0],160)):exact.append({'key':m.group(1),'title':title,'state':'planned'})
    accepted=block(decision,['Accepted scope','Phạm vi chấp nhận'])
    completed=set(re.findall(r'\b[A-Z]+\d+\b',accepted.strip().split('\n\n')[0])) if status(accepted.strip().split('\n\n')[0])=='completed' else set()
    for item in exact:
        if item['key'] in completed:item['state']='completed'
    plan_items=exact or [{'key':str(i),'title':p,'state':'unknown'} for i,p in enumerate(plans or stage['work'])]
    maturity=[]
    # Explicit positive booleans only; unrelated evidence words and negations prove nothing.
    for key,label in [('accepted_local_verified_baseline','local'),('actual_client_verified','client'),('cross_platform_verified','multi-environment'),('owner_field_verified','field'),('release_published_or_deployed','released')]:
        if set(re.findall(r'\b'+key+r'=(true|false)\b',decision))=={'true'}:maturity.append(label)
    return {'purpose':stage['purpose'] or text(field(charter,['PHASE ESSENCE','Purpose','Mục đích']) or ''),
            'outcomes':stage['outcomes'] or [v for v in [text(field(charter,['HUMAN OUTCOME','Expected outcome']) or '')] if v],
            'plan':plan_items,'exit':stage['exit'] or items(charter,['Exit conditions','Điều kiện hoàn tất']),
            'dependencies':items(charter,['Dependencies','Phụ thuộc']),
            'blockers':items(charter,['Current blockers','Blockers','Blocker hiện tại']),
            'risks':items(charter,['Risks','Rủi ro']), 'unknowns':items(charter,['Unknowns','Điều chưa rõ']),
            'deferrals':items(charter,['Deferrals','Hoãn']), 'evidence':maturity,
            'acceptance':status(field(decision,['Decision','Trạng thái','Status'])),
            'gate':gate_info(stage['_body'])}


def project_view(service,selected=None):
    """Finite root-aware projection. Errors expose no source bodies or local paths."""
    result={'ok':False,'mutation_authority':False,'schema_version':1,'availability':'unavailable',
            'data_quality':'unavailable','stages':[],'tasks':[],'owner_action':'unknown'}
    try:
        sources=Sources(service.root.parent);start_head=service.head()
        binding=sources.json('.agents/project/project-binding.json');pid=token(binding.get('project_id'))
        if not pid or pid!=service.binding().get('project_id'):raise ValueError('project identity')
        entrypoints=binding.get('context_entrypoints',[])
        if 'docs/roadmap.md' not in entrypoints or 'docs/context/current-status.md' not in entrypoints:raise ValueError('undeclared authority')
        roadmap=sources.doc('docs/roadmap.md');current=sources.doc('docs/context/current-status.md')
        stages=stage_records(roadmap)
        if not stages:raise ValueError('no supported roadmap')
        title,now=current_block(current);gate=gate_info(now)
        # Leading authoritative summary may explicitly mark a stage unopened.
        for stage in stages:
            identity=re.sub(r'[^a-z0-9]','',stage['key'].casefold())
            mentions=re.findall(r'\b([A-Za-z]+-?\d+(?:\.\d+)?)\s*(?:\*\*)?\s*(UNOPENED|ACCEPTED\s*/\s*CLOSED)\b',now,re.I)
            states={status(v) for k,v in mentions if re.sub(r'[^a-z0-9]','',k.casefold())==identity}
            if len(states)==1:
                st=states.pop()
                if stage['state'] not in ('unknown',st):stage['state']='ambiguous'
                else:stage['state']=st
        currents=[i for i,s in enumerate(stages) if s['state']=='current'];done=[i for i,s in enumerate(stages) if s['state']=='completed']
        position=currents[0] if len(currents)==1 else done[-1] if not currents and done else None
        selected_stage=next((s for s in stages if s['id']==selected),None) if selected is not None else stages[position] if position is not None else stages[0]
        if selected_stage is None:raise ValueError('invalid selector')
        phase_detail=detail(sources,selected_stage)
        if any(s['state']=='ambiguous' for s in stages):position=None
        done=[i for i,s in enumerate(stages) if s['state']=='completed']
        observation=observe(service)
        ledger=sources.json('.agents/project/context/active-tasks.json')
        safe_tasks=[]
        ledger_ref=next((r for r in observation.get('source_refs',[]) if r.get('path')=='project/context/active-tasks.json'),{})
        tasks_known=bool(observation.get('known') and observation.get('project',{}).get('project_id')==pid and ledger.get('project_id')==pid and ledger_ref.get('sha256')==sha(sources.window.read('.agents/project/context/active-tasks.json')))
        if tasks_known:
            ids={t.get('id') for t in observation.get('tasks',[])}
            for task in ledger.get('tasks',[])[:20]:
                if task.get('id') in ids:
                    safe_tasks.append({'id':token(task.get('id')),'title':text(task.get('title'),160),
                                       'owner':text(task.get('owner'),80),'state':task.get('status'),'type':'project-work','liveness':'unknown'})
        quality='refresh' if observation.get('freshness')=='STALE' else 'incomplete' if observation.get('coherence')!='COHERENT' else 'updated'
        try:genesis=sources.json('.agents/project/genesis.json')
        except (ValueError,TypeError):genesis={}
        value=mission(genesis,pid,sources)
        result.update(ok=True,availability='available',project={'name':pid,'mission':value,'source_language':'original'},
                      stages=[{k:v for k,v in s.items() if not k.startswith('_') and k not in ('key','work','exit','outcomes','purpose')} for s in stages],
                      position=stages[position]['id'] if position is not None and len(currents)<2 else None,
                      selected=selected_stage['id'],phase=phase_detail,initiative=text(title,200),
                      next=gate['next'],waiting_on=gate['waiting_on'],owner_action=gate['owner_action'],decision=gate['decision'],
                      later=stages[position+1]['title'] if position is not None and position+1<len(stages) else None,
                      recent=[{'title':stages[i]['title'],'state':'completed'} for i in done[-3:]],tasks=safe_tasks,
                      tasks_available=tasks_known, data_quality=quality,
                      diagnostics={'source_refs':sources.window.refs(),'coherence':observation.get('coherence'),'freshness':observation.get('freshness'),
                                   'observed_from':observation.get('observed_from'),'observed_to':observation.get('observed_to'),
                                   'limitations':['NO_LIVENESS_WITNESS','NO_ATOMIC_PROJECT_SNAPSHOT','SOURCE_NARRATIVE_ORIGINAL_LANGUAGE','UNAVAILABLE_FIELDS_NOT_INFERRED']})
        if sources.window.changed() or start_head!=service.head():
            return {'ok':False,'mutation_authority':False,'availability':'changed','data_quality':'refresh','stages':[],'tasks':[],'owner_action':'unknown'}
        return bounded(result)
    except (OSError,ValueError,TypeError,KeyError,AttributeError,UnicodeError):
        return {'ok':False,'mutation_authority':False,'schema_version':1,'availability':'unavailable','data_quality':'unavailable','stages':[],'tasks':[],'owner_action':'unknown'}
