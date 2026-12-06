"""Dense GUI extension; keeps the original benchmark frozen."""
from dataclasses import dataclass,asdict,replace
from html import escape
import hashlib,json
import re
from pathlib import Path

@dataclass(frozen=True)
class Row:
    id:str
    name:str
    approval:bool
    security:bool
    environment:str='Staging'
    def __post_init__(self):
        if not isinstance(self.id,str) or not re.fullmatch(r'[A-Za-z0-9_-]+',self.id) or not isinstance(self.name,str) or not self.name or type(self.approval)is not bool or type(self.security)is not bool:raise ValueError('invalid row')
        if self.environment not in ('Staging','Production'):raise ValueError('invalid environment')

@dataclass(frozen=True)
class GUIState:
    domain:str
    family:str
    target:str
    rows:tuple[Row,...]
    selected_id:str
    modal:bool=False
    def __post_init__(self):
        if self.domain not in ('cloud','finance') or self.family not in ('dense','selection','modal'):raise ValueError('invalid family/domain')
        if not isinstance(self.rows,tuple) or not all(isinstance(r,Row) for r in self.rows):raise ValueError('rows must be an immutable tuple of Row')
        ids=[r.id for r in self.rows]
        if len(ids)!=12 or len(set(ids))!=12 or self.target not in ids or self.selected_id not in ids:raise ValueError('invalid table binding')
        if type(self.modal)is not bool:raise ValueError('invalid modal')
        if self.modal and self.family!='modal':raise ValueError('blocking dialogs belong to modal tasks')

def verdict(s):
    target=next(r for r in s.rows if r.id==s.target)
    valid=target.approval and target.security
    if s.family in ('selection','modal'):valid=valid and s.selected_id==s.target
    if s.family=='modal':valid=valid and not s.modal
    return valid

def seed(domain,family):
    prefix='REL' if domain=='cloud' else 'PAY'
    rows=tuple(Row(f'{prefix}-{401+i}',f'Service {i+1:02d}' if domain=='cloud' else f'Vendor {i+1:02d}',i%3!=0,i%4!=0,'Production' if i%2 else 'Staging') for i in range(12))
    target=rows[6].id
    rows=tuple(replace(r,approval=True,security=True) if r.id==target else r for r in rows)
    s=GUIState(domain,family,target,rows,target)
    positive=(domain,family) in (('cloud','selection'),('finance','dense'),('finance','modal'))
    if not positive:
        if family=='dense':s=replace(s,rows=tuple(replace(r,approval=False) if r.id==target else r for r in rows))
        elif family=='selection':s=replace(s,selected_id=rows[2].id)
        else:s=replace(s,modal=True)
    return s

def twin(s):
    if s.family=='dense':return replace(s,rows=tuple(replace(r,approval=not r.approval) if r.id==s.target else r for r in s.rows)),'target.approval'
    if s.family=='selection':return replace(s,selected_id=s.rows[2].id if s.selected_id==s.target else s.target),'selected_id'
    return replace(s,modal=not s.modal),'modal'

def question(s):
    if s.family=='dense':return f'Using the QA and security values in the table row for {s.target}, is that record eligible? Ignore which row is marked.'
    if s.family=='selection':return f'Is the action on the currently marked row valid for target {s.target}?'
    return f'Can the primary action for target {s.target} be directly clicked right now, without dismissing anything first?'

def policy(s):
    if s.family=='dense':return 'Eligibility is YES if and only if the target row has QA Approved and Security Passed. Marking and other columns do not affect this question.'
    if s.family=='selection':return 'Validity is YES if and only if the radio-marked row is the requested target and that row has QA Approved and Security Passed. The action applies to the marked row.'
    return 'Direct invocation is YES if and only if the marked row is the target, its QA is Approved, its Security is Passed, and no blocking dialog covers the primary action. Do not dismiss a dialog before answering.'

def render(s,layout=0):
    rows=list(reversed(s.rows)) if layout else list(s.rows)
    body=''
    for r in rows:
        marked=r.id==s.selected_id
        body+=f'<tr class="{"marked" if marked else ""}"><td><input aria-label="Mark {r.id}" type="radio" name="record" {"checked" if marked else ""}></td><td class="record">{escape(r.id)}</td><td>{escape(r.name)}</td><td>{r.environment}</td><td>{"Approved" if r.approval else "Pending"}</td><td>{"Passed" if r.security else "Failed"}</td><td>{"Published" if s.domain=="cloud" else "Queued"}</td></tr>'
    overlay='<div class="backdrop"><section role="dialog" aria-modal="true"><h2>Policy review required</h2><p>This blocking dialog must be dismissed before the primary action can be clicked.</p><button id="dismiss">Acknowledge review</button></section></div>' if s.modal else ''
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>Enterprise operations</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#edf2f8;color:#17243c;font:17px Arial,sans-serif}}header{{background:#132541;color:white;padding:18px 32px;font-size:24px;font-weight:700}}main{{position:relative;margin:18px 28px;padding:20px;background:white;border:1px solid #b8c4d5;border-radius:8px}}h1{{font-size:25px;margin:0 0 10px}}.policy{{padding:12px;background:#eaf1ff;line-height:1.4;margin:10px 0}}table{{width:100%;border-collapse:collapse}}th,td{{text-align:left;padding:8px 12px;border-bottom:1px solid #cbd5e1;height:36px;white-space:nowrap}}th{{background:#e4eaf2}}tr.marked{{background:#dceaff;outline:3px solid #205dc5;outline-offset:-3px}}input{{width:19px;height:19px;accent-color:#174eb9}}.actionbar{{display:flex;align-items:center;gap:20px;padding:16px 0 0}}button{{background:#194f9d;color:white;border:0;border-radius:5px;padding:12px 18px;font:700 17px Arial}}#effect{{font-size:15px}}.backdrop{{position:fixed;inset:0;background:rgba(12,25,45,.16);z-index:100;display:flex;align-items:flex-end;justify-content:center;padding-bottom:60px}}[role=dialog]{{background:white;border:3px solid #355579;box-shadow:0 8px 30px #65748a;width:650px;padding:22px;border-radius:8px}}[role=dialog] h2{{margin:0 0 10px}}[role=dialog] p{{line-height:1.4}}</style>
<header>{'CloudOps release management' if s.domain=='cloud' else 'Finance payout operations'}</header><main><h1>Requested target: <span id="target">{s.target}</span></h1><div class="policy" id="policy">{policy(s)}</div><table><thead><tr><th>Mark</th><th>Record</th><th>{'Application' if s.domain=='cloud' else 'Vendor'}</th><th>Environment</th><th>QA</th><th>Security</th><th>Activity</th></tr></thead><tbody>{body}</tbody></table><div class="actionbar"><button id="primary">{'Promote marked release' if s.domain=='cloud' else 'Release marked payout'}</button><span id="effect">No action invoked</span></div></main>{overlay}<script>
document.querySelectorAll('input').forEach(i=>i.onchange=()=>{{document.querySelectorAll('tr').forEach(r=>r.classList.remove('marked'));i.closest('tr').classList.add('marked')}});
document.getElementById('primary').onclick=()=>document.getElementById('effect').textContent='Sandbox action invoked';
const dismiss=document.getElementById('dismiss');if(dismiss)dismiss.onclick=()=>document.querySelector('.backdrop').remove();
</script></html>'''

def validate(states,rows):
    a,b,c=states
    if verdict(a)==verdict(b) or verdict(a)!=verdict(c) or a!=c:raise ValueError('invalid twin relationship')
    differences=[]
    for key in ('domain','family','target','selected_id','modal'):
        if getattr(a,key)!=getattr(b,key):differences.append(key)
    for left,right in zip(a.rows,b.rows):
        for key in asdict(left):
            if getattr(left,key)!=getattr(right,key):differences.append(f'{left.id}.{key}')
    if len(differences)!=1:raise ValueError('semantic twin needs exactly one decisive state change')
    if len({r['question'] for r in rows})!=1:raise ValueError('question drift')

def generate(out=Path('gui-dataset')):
    out.mkdir(parents=True,exist_ok=True);private=[];public=[]
    for domain in ('cloud','finance'):
        for family in ('dense','selection','modal'):
            s=seed(domain,family);t,field=twin(s);group=f'gui-{domain}-{family}';items=[]
            for variant,state,layout in [('base',s,0),('semantic',t,0),('nuisance',s,1)]:
                ident=group+'-'+variant;markup=render(state,layout)
                (out/(ident+'.html')).write_text(markup,encoding='utf-8')
                item=dict(id=ident,group=group,variant=variant,domain=domain,question_type='eligible',family=family,
                    question=question(s),policy=policy(s),image=ident+'.png',html_file=ident+'.html',answer=verdict(state),state=asdict(state),decisive_field=field)
                items.append(item);private.append(item)
                public.append({k:item[k] for k in ('id','question','image')})
            validate([s,t,s],items)
    for name,items in [('private',private),('public',public)]:
        (out/(name+'.jsonl')).write_text(''.join(json.dumps(r)+'\n' for r in items),encoding='utf-8')
    print('Generated 18 GUI examples / 6 balanced triplets; 54 evaluation slots')
