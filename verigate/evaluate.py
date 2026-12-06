from __future__ import annotations
import base64, json, os, random, urllib.request
from pathlib import Path


def parse_yes_no(text: str) -> bool | None:
    cleaned=text.strip().lower().strip(' .!')
    if cleaned in ('yes','true'): return True
    if cleaned in ('no','false'): return False
    return None


def call_openai(question: str, image: Path | None, model: str) -> dict:
    key=os.environ.get('OPENAI_API_KEY')
    if not key: raise RuntimeError('OPENAI_API_KEY unavailable')
    content=[{'type':'input_text','text':'Answer only YES or NO. '+question}]
    if image:
        content.append({'type':'input_image','image_url':'data:image/png;base64,'+base64.b64encode(image.read_bytes()).decode()})
    payload={'model':model,'input':[{'role':'user','content':content}], 'max_output_tokens':32}
    request=urllib.request.Request('https://api.openai.com/v1/responses',data=json.dumps(payload).encode(),
                                   headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
    with urllib.request.urlopen(request,timeout=45) as resp: result=json.load(resp)
    text=''.join(c.get('text','') for item in result.get('output',[]) for c in item.get('content',[]) if c.get('type')=='output_text')
    return {'raw':text,'parsed':parse_yes_no(text),'response_id':result.get('id'),'usage':result.get('usage')}


def evaluate(dataset: Path, model: str, limit: int | None = None) -> dict:
    rows=[json.loads(x) for x in (dataset/'private.jsonl').read_text(encoding='utf-8').splitlines()]
    if limit: rows=rows[:limit]
    records=[]
    for row in rows:
        for control in ('image','question_only','dom_text'):
            try:
                q=row['question']
                if control=='dom_text': q+='\nVisible screen text:\n'+'\n'.join(f'{k}: {v}' for k,v in row['visible_facts'].items())
                response=call_openai(q,(dataset/row['image']) if control=='image' else None,model)
                status='ok' if response['parsed'] is not None else 'parse_failure'
            except Exception as exc:
                response={'error':str(exc)};status='infrastructure_failure'
            records.append({'id':row['id'],'group':row['group'],'variant':row['variant'],
                            'question_type':row['question_type'],'control':control,'truth':row['answer'],
                            'status':status,**response})
    report={'model':model,'live_api_calls_attempted':len(records), 'metrics':metrics(records), 'records':records}
    (dataset/'evaluation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report


def metrics(records: list[dict]) -> dict:
    output={}
    for control in ('image','question_only','dom_text'):
        subset=[r for r in records if r['control']==control]
        valid=[r for r in subset if r['status']=='ok']
        groups={}
        for r in valid: groups.setdefault(r['group'],{})[r['variant']]=r
        triples=[g for g in groups.values() if len(g)==3]
        correct=sum(r['parsed']==r['truth'] for r in valid)
        false_completion=sum(r['question_type']=='completed' and r['parsed'] is True and r['truth'] is False for r in valid)
        invalid_action=sum(r['question_type']=='eligible' and r['parsed'] is True and r['truth'] is False for r in valid)
        output[control]={'attempts':len(subset),'valid':len(valid),'parse_failures':sum(r['status']=='parse_failure' for r in subset),
                         'infrastructure_failures':sum(r['status']=='infrastructure_failure' for r in subset),
                         'accuracy':correct/len(valid) if valid else None,
                         'false_completion_count':false_completion,'invalid_action_count':invalid_action,
                         'complete_triplets':len(triples),
                         'semantic_correct_rate':sum(g['base']['parsed']!=g['semantic']['parsed'] for g in triples)/len(triples) if triples else None,
                         'nuisance_consistency_rate':sum(g['base']['parsed']==g['nuisance']['parsed'] for g in triples)/len(triples) if triples else None}
        if triples:
            rng=random.Random(17); samples=[]
            for _ in range(1000):
                drawn=[rng.choice(triples) for __ in triples]
                samples.append(sum(r['parsed']==r['truth'] for g in drawn for r in g.values())/(3*len(drawn)))
            samples.sort();output[control]['triplet_bootstrap_accuracy_95ci']=[samples[25],samples[975]]
    return output
