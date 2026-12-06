import html,json
from pathlib import Path
from run_full import DATASETS

groups={}
for dataset in (*DATASETS,'gui-dataset'):
    if not (Path(dataset)/'private.jsonl').exists():continue
    for r in map(json.loads,(Path(dataset)/'private.jsonl').read_text().splitlines()):
        groups.setdefault(r['group'],[]).append({'id':r['id'],'variant':r['variant'],'question':r['question'],'answer':r['answer'],'image':dataset+'/'+r['image']})
data=json.dumps(groups).replace('</','<\\/')
page='''<!doctype html><html lang="en"><meta charset="utf-8"><title>VeriGate-UI evidence viewer</title>
<style>body{font:17px system-ui;background:#eef2f7;color:#17243c;padding:24px}header{display:flex;align-items:center;gap:20px}select,button{font:inherit;padding:8px}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.card{background:white;padding:12px;border-radius:10px}img{width:100%}a{color:#124890}.truth{display:none}.reveal .truth{display:block}p{max-width:1000px}</style>
<header><h1>VeriGate-UI</h1><select id="group" aria-label="Triplet"></select><button id="reveal">Show/hide reference answers</button></header>
<p>Evaluator evidence viewer. Screens are synthetic fixtures. Compare the one decisive change with the layout-only variant. Click any screenshot for full resolution. This viewer contains private answers and must not be sent as model input.</p>
<p id="question"></p><main class="grid" id="cards"></main><p><a href="BENCHMARK.md">Actual benchmark report</a> · <a href="BLOCKERS.md">Limits and blockers</a></p>
<script>const data=DATA;const select=document.getElementById('group');
for(const name of Object.keys(data)){const o=document.createElement('option');o.textContent=name;select.append(o)}
function show(){const rows=data[select.value];document.getElementById('question').textContent=rows[0].question;
document.getElementById('cards').replaceChildren(...rows.map(r=>{const c=document.createElement('article');c.className='card';const h=document.createElement('h2');h.textContent=r.variant;const a=document.createElement('a');a.href=r.image;a.target='_blank';const i=document.createElement('img');i.src=r.image;i.alt=r.id;a.append(i);const p=document.createElement('p');p.className='truth';p.textContent='Reference: '+(r.answer?'YES':'NO');c.append(h,a,p);return c}))}
select.onchange=show;document.getElementById('reveal').onclick=()=>document.body.classList.toggle('reveal');show();</script></html>'''
Path('viewer.html').write_text(page.replace('DATA',data),encoding='utf-8');print(f'Built local evaluator viewer for {len(groups)} triplets')
