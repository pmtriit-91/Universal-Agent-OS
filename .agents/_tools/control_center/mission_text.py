"""Finite documentation grammar and minimized Owner narratives, never Markdown rendering."""
from __future__ import annotations
import re

SENSITIVE = re.compile(r'(?i)(password|credential|secret|bearer|api[_ -]?key|access[_ -]?token|private reasoning|private prompt|raw conversation|BEGIN .*PRIVATE KEY|[\w.+-]+@[\w.-]+\.[a-z]{2,}|https?://|file://|/Users/|/home/)')
CODE = re.compile(r'\b(?:[A-Z][A-Z0-9]*_){1,}[A-Z0-9_]+\b|\b[a-f0-9]{7,64}\b|\b[A-Z]{1,4}\d+(?:-[A-Z0-9]+)+\b')
JARGON = {'authority':'nguồn xác lập', 'coherence':'tính nhất quán', 'projection':'bản trình bày', 'Context':'thông tin dự án', 'context':'thông tin dự án', 'transaction':'thao tác được kiểm soát', 'mutation':'thay đổi', 'rollback':'khôi phục trạng thái trước', 'handoff':'bàn giao', 'review':'kiểm tra', 'checkpoint':'mốc kiểm tra', 'freshness':'độ mới', 'canonical':'chính thức', 'runtime':'hệ thống', 'phase':'giai đoạn', 'Owner':'chủ dự án', 'owner':'chủ dự án', 'gate':'bước kiểm tra', 'agent':'trợ lý', 'Agent':'trợ lý'}

def text(value, limit=360):
    """Only explicitly selected narrative fields. Sensitive fields fail closed in full."""
    if not isinstance(value, str) or len(value) > 4000 or SENSITIVE.search(value):
        return None
    value = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', value)
    value = re.sub(r'`[^`]*`', '', value)
    value = re.sub(r'[*#<>|]', '', value)
    value = CODE.sub('', value)
    value = re.sub(r'\b(?:docs|project|\.agents)/\S+|\b\S+\.(?:json|md|py|js)\b', '', value)
    value = re.sub(r'\b(?:CLI|MCP|CSP|API|HTTP|Git|JSON|schema)\b', '', value)
    value = re.sub(r'\b[A-Z]+\d+(?:/UX\d+)?\b', '', value)
    value = re.sub(r'\s+', ' ', value)
    for old,new in {'authority/consumer/journey inventory':'Sources, users and their journeys', 'contract binding':'Agree on the supported effects', 'falsification':'Try to disprove the proposed behavior', 'evidence-driven remediation':'Correct problems found in checks', 'matched verification/cumulative review/ handoff':'Verify the result and hand over', 'opening':'Start the stage'}.items():
        value=value.replace(old,new)
    vietnamese = bool(re.search(r'[À-ỹ]', value))
    phrases = {'Fresh hoặc successor agent':'Trợ lý mới hoặc tiếp nhận lại công việc', 'internal skill/path':'chi tiết vận hành', 'micro-step':'bước nhỏ', 'risk ceiling':'giới hạn rủi ro', 'external/irreversible decisions':'quyết định có tác động bên ngoài hoặc không thể đảo ngược', 'mission':'mục tiêu', 'state/consequence':'trạng thái và tác động', 'control hợp lệ':'điều khiển hợp lệ', 'raw':'tệp vận hành', 'Project Genesis và Constitution':'Định nghĩa và nguyên tắc dự án', 'Control Center':'Bảng điều khiển', 'Continuity':'khả năng tiếp tục', 'Scale, resilience và portability':'Mở rộng, phục hồi và chuyển môi trường', 'baseline':'nền tảng', 'Research Runtime':'công cụ nghiên cứu', 'Hardening':'Gia cố', 'host-skill precedence':'thứ tự ưu tiên công cụ', 'Skill Intelligence và Assembly':'Lựa chọn và kết hợp công cụ'}
    if vietnamese:
        for old,new in phrases.items():value=value.replace(old,new)
    for key, friendly in (JARGON.items() if vietnamese else []):
        value = re.sub(r'\b'+key+r'\b', friendly, value)
    if not vietnamese:
        for old,new in {'authoritative':'verified', 'authorities':'sources', 'authority':'governing source', 'transaction':'reviewed operation', 'coherence':'consistency', 'projection':'view'}.items():
            value = re.sub(r'\b'+old+r'\b',new,value)
    value = re.sub(r'\s+', ' ', value).strip(' :;,-—')
    if not value or not re.search(r'[a-zA-ZÀ-ỹ]', value): return None
    return value[:limit].rsplit(' ',1)[0]+'…' if len(value)>limit else value


def sections(document, level=3):
    pattern = re.compile(r'^'+('#'*level)+r' (.+)$', re.M)
    matches = list(pattern.finditer(document))
    return [(m.group(1).strip(), document[m.end():matches[i+1].start() if i+1<len(matches) else len(document)]) for i,m in enumerate(matches)]


def field(document, labels, max_chars=3000):
    names='|'.join(re.escape(v) for v in labels)
    found=re.search(r'(?im)^(?:\*\*)?(?:'+names+r')(?:\*\*)?\s*:(?:\*\*)?\s*([^\n]*(?:\n(?!\s*$|#{1,6} |\*\*|\w[^\n]{0,50}:)[^\n]+)*)',document)
    return found.group(1).strip()[:max_chars] if found else None


def block(document, names):
    for title, body in sections(document,2):
        if title.casefold() in {v.casefold() for v in names}:return body.split('\n## ')[0]
    # Plain labelled finite list, ending at the next blank paragraph after its items.
    label=field(document,names)
    if label:return label
    found=re.search(r'(?im)^(?:'+ '|'.join(re.escape(v) for v in names)+r'):\s*\n\s*\n((?:[-*] [^\n]+(?:\n +[^\n]+)*\n?\s*)+)',document)
    return found.group(1) if found else ''


def items(document, names, maximum=12):
    body=block(document,names)
    values=re.findall(r'(?m)^\s*(?:[-*]|\d+[.)])\s+([^\n]+(?:\n {2,}[^\n]+)*)',body)
    if not values and body:values=[body]
    return [v for raw in values[:maximum] if (v:=text(raw))]


def status(raw):
    if not raw:return 'unknown'
    # Earliest declaration wins; later references to successor phases are not own state.
    raw=re.sub(r'[*`]', '', raw).casefold()
    rules=[('unopened',r'\bunopened\b|chưa mở|not started'),('deferred',r'\bdeferred\b|hoãn'),('blocked',r'\bblocked\b|bị chặn'),('completed',r'\baccepted\b|\bclosed\b|chấp nhận|hoàn thành|hoàn tất|\bcompleted\b|handed_off'),('current',r'\bactive\b|đang thực hiện|in progress|\bopened\b')]
    matches=[]
    for label,pattern in rules:
        m=re.search(pattern,raw[:220])
        if not m:continue
        if label=='completed' and re.search(r'(?:not|chưa|không)(?:\s+(?:yet|được))?\s*$',raw[:m.start()]):label='unknown'
        matches.append((m.start(),label))
    return min(matches)[1] if matches else 'unknown'


def links(document):
    return re.findall(r'\[([^\]]{1,160})\]\(([^)\s]{1,220})\)',document)


def phase_sections(roadmap):
    # Explicit programme/journey section scopes unrelated level-three headings out.
    candidates=sections(roadmap,2)
    body=next((b for h,b in candidates if h.casefold() in {'trình tự chương trình đang hoạt động','roadmap','project journey','journey','lộ trình'}),roadmap)
    return sections(body,3)[:50]
