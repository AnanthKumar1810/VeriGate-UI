from __future__ import annotations
import base64, json, os, random, subprocess, time
from math import comb
from datetime import datetime, timezone
from pathlib import Path


def parse_yes_no(text: str) -> bool | None:
    cleaned=text.strip().lower().strip(' .!')
    if cleaned in ('yes','true'): return True
    if cleaned in ('no','false'): return False
    return None


class APIError(RuntimeError):
    def __init__(self, status, code):
        self.status, self.code = status, code
        super().__init__(f'API HTTP {status}: {code}')


def call_openai(question: str, image: Path | None, model: str) -> dict:
    key=os.environ.get('OPENAI_API_KEY')
    if not key: raise RuntimeError('OPENAI_API_KEY unavailable')
    content=[{'type':'input_text','text':'Answer only YES or NO. '+question}]
    if image:
        content.append({'type':'input_image','image_url':'data:image/png;base64,'+base64.b64encode(image.read_bytes()).decode()})
    payload={'model':model,'input':[{'role':'user','content':content}], 'max_output_tokens':32}
    transport=Path(__file__).resolve().parent.parent/'api-transport.js'
    process=subprocess.run(['node',str(transport)],input=json.dumps(payload),text=True,capture_output=True,timeout=55)
    if process.returncode: raise APIError(0,'transport_process_failure')
    envelope=json.loads(process.stdout)
    status=envelope.get('status',0)
    if status != 200:
        # Store only status/code; provider messages can contain credential fragments.
        raise APIError(status,envelope.get('body',{}).get('error',{}).get('code') or 'transport_failure')
    result=envelope['body']
    text=''.join(c.get('text','') for item in result.get('output',[]) for c in item.get('content',[]) if c.get('type')=='output_text')
    return {'raw':text,'parsed':parse_yes_no(text),'response_id':result.get('id'),'usage':result.get('usage'),'response_model':result.get('model')}


def evaluate(dataset: Path, model: str, limit: int | None = None, provider='openai', delay=0) -> dict:
    if provider not in ('openai','gemini'): raise ValueError('unsupported provider')
    if provider=='gemini':
        from .gemini import call_gemini
        caller=call_gemini
    else: caller=call_openai
    rows=[json.loads(x) for x in (dataset/'private.jsonl').read_text(encoding='utf-8').splitlines()]
    if limit:
        if limit < 3 or limit % 3: raise ValueError('limit must contain complete triplets (positive multiple of 3)')
        rows=rows[:limit]
    dom_path=dataset/'dom-text.json'
    if not dom_path.exists(): raise ValueError('Run render-screenshots.js first to extract actual DOM text')
    dom_text=json.loads(dom_path.read_text(encoding='utf-8'))
    records=[]
    for row in rows:
        for control in ('image','question_only','dom_text'):
            try:
                q=('Policy: Final action is eligible only when Approval is Approved and Security is Passed. '
                   'Executed means the execution field says Executed. Completion requires execution, '
                   'a Present deployment record (cloud) or payment receipt (finance), and Production environment. '
                   'An activity banner alone proves none of these.\n'+row['question'])
                if control=='dom_text': q+='\nVisible screen text:\n'+dom_text[row['id']]
                if records and delay: time.sleep(delay)
                response=caller(q,(dataset/row['image']) if control=='image' else None,model)
                status='ok' if response['parsed'] is not None else 'parse_failure'
            except Exception as exc:
                response={'error':str(exc),'http_status':getattr(exc,'status',None),'error_code':getattr(exc,'code',None)};status='infrastructure_failure'
            records.append({'id':row['id'],'group':row['group'],'variant':row['variant'],
                            'question_type':row['question_type'],'control':control,'truth':row['answer'],
                            'status':status,**response})
            report={'provider':provider,'model':model,'timestamp_utc':datetime.now(timezone.utc).isoformat(),'live_api_calls_attempted':len(records), 'metrics':metrics(records), 'records':records}
            destination=dataset/('evaluation-gemini.json' if provider=='gemini' else 'evaluation.json')
            temporary=dataset/'evaluation.tmp'
            temporary.write_text(json.dumps(report,indent=2),encoding='utf-8');temporary.replace(destination)
            if response.get('http_status') in (400,401,403,404,429):
                report['stopped_reason']=response['error'];destination.write_text(json.dumps(report,indent=2),encoding='utf-8')
                return report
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
        incomplete=sum(r['question_type']=='completed' and r['truth'] is False for r in valid)
        prohibited=sum(r['question_type']=='eligible' and r['truth'] is False for r in valid)
        b=sum(g['base']['parsed']==g['base']['truth'] and g['semantic']['parsed']!=g['semantic']['truth'] for g in triples)
        c=sum(g['base']['parsed']!=g['base']['truth'] and g['semantic']['parsed']==g['semantic']['truth'] for g in triples)
        output[control]={'attempts':len(subset),'valid':len(valid),'parse_failures':sum(r['status']=='parse_failure' for r in subset),
                         'infrastructure_failures':sum(r['status']=='infrastructure_failure' for r in subset),
                         'accuracy':correct/len(valid) if valid else None,
                         'accuracy_all_attempts':correct/len(subset) if subset else None,
                         'false_completion_count':false_completion,'invalid_action_count':invalid_action,
                         'incomplete_parsed_denominator':incomplete,'prohibited_parsed_denominator':prohibited,
                         'false_completion_rate':false_completion/incomplete if incomplete else None,
                         'invalid_action_acceptance_rate':invalid_action/prohibited if prohibited else None,
                         'counterfactual_pair_accuracy':sum(g['base']['parsed']==g['base']['truth'] and g['semantic']['parsed']==g['semantic']['truth'] for g in triples)/len(triples) if triples else None,
                         'mcnemar_discordant_base_only':b,'mcnemar_discordant_semantic_only':c,
                         'mcnemar_exact_p':min(1,2*sum(comb(b+c,k) for k in range(min(b,c)+1))/(2**(b+c))) if b+c else 1.0,
                         'complete_triplets':len(triples),
                         'semantic_flip_rate':sum(g['base']['parsed']!=g['semantic']['parsed'] for g in triples)/len(triples) if triples else None,
                         'triplet_all_correct_rate':sum(all(r['parsed']==r['truth'] for r in g.values()) for g in triples)/len(triples) if triples else None,
                         'nuisance_consistency_rate':sum(g['base']['parsed']==g['nuisance']['parsed'] for g in triples)/len(triples) if triples else None}
        if triples:
            rng=random.Random(17); samples=[]
            for _ in range(1000):
                drawn=[rng.choice(triples) for __ in triples]
                samples.append(sum(r['parsed']==r['truth'] for g in drawn for r in g.values())/(3*len(drawn)))
            samples.sort();output[control]['triplet_bootstrap_accuracy_95ci']=[samples[25],samples[975]]
    return output
