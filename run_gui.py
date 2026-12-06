"""Paced, resumable evaluation of the frozen GUI extension (54 slots)."""
import argparse,hashlib,json,time
from datetime import datetime,timezone
from pathlib import Path
from verigate.gemini import call_gemini
from verigate.gui_oracle import decide
from verigate.evaluate import metrics

def run(maximum=18,delay=4.5):
    folder=Path('gui-dataset');destination=folder/'evaluation.json';model='gemini-3.5-flash-lite'
    rows=list(map(json.loads,(folder/'private.jsonl').read_text().splitlines()))
    audited={r['id']:r for r in json.loads((folder/'audit.json').read_text())}
    dom=json.loads((folder/'dom-text.json').read_text())
    prior=json.loads(destination.read_text()) if destination.exists() else {}
    if prior and prior['model']!=model:raise ValueError('model mismatch')
    records=[r for r in prior.get('records',[]) if r['status']!='infrastructure_failure']
    done={(r['id'],r['control']) for r in records};started=0;stop=None
    def save():
        report=dict(model=model,provider='gemini',expected_requests=54,records=records,metrics=metrics(records),
                    timestamp_utc=datetime.now(timezone.utc).isoformat(),requests_this_run=started,stopped_reason=stop,
                    protocol=dict(temperature=0,maxOutputTokens=256,answer_format='YES/NO',delay=delay))
        tmp=destination.with_suffix('.tmp');tmp.write_text(json.dumps(report,indent=2));tmp.replace(destination)
    for row in rows:
        item=audited[row['id']]
        if item['status']!='pass' or decide(item['facts'],row['family'])!=row['answer']:raise ValueError('browser oracle mismatch')
        image_hash=hashlib.sha256((folder/row['image']).read_bytes()).hexdigest()
        if item['image_sha256']!=image_hash:raise ValueError('image changed since audit')
        for control in ('image','question_only','dom_text'):
            prompt=row['policy']+'\n'+row['question']
            if control=='dom_text':prompt+='\nVisible screen text:\n'+dom[row['id']]
            prompt_hash=hashlib.sha256(('Answer only YES or NO. '+prompt).encode()).hexdigest()
            old=next((r for r in records if (r['id'],r['control'])==(row['id'],control)),None)
            if old:
                if old['prompt_sha256']!=prompt_hash or old.get('image_sha256')!=(image_hash if control=='image' else None):raise ValueError('checkpoint inputs changed')
                continue
            if started>=maximum:save();return
            if started:time.sleep(delay)
            started+=1;before=time.monotonic()
            try:
                result=call_gemini(prompt,folder/row['image'] if control=='image' else None,model)
                status='ok' if result['parsed'] is not None else 'parse_failure'
            except Exception as exc:
                result={'error':str(exc),'http_status':getattr(exc,'status',None),'error_code':getattr(exc,'code',None)};status='infrastructure_failure';stop=str(exc)
            record=dict(id=row['id'],group=row['group'],variant=row['variant'],domain=row['domain'],family=row['family'],
                question_type='eligible',truth=row['answer'],control=control,status=status,prompt_sha256=prompt_hash,
                image_sha256=image_hash if control=='image' else None,latency_seconds=round(time.monotonic()-before,3),**result)
            records.append(record)
            with (folder/'attempts.jsonl').open('a') as ledger:ledger.write(json.dumps(record)+'\n')
            save();print(f'saved {len(records)}/54 {row["id"]} {control} {status}',flush=True)
            if stop:return
    save()

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--max-requests',type=int,default=18);p.add_argument('--delay',type=float,default=4.5);a=p.parse_args();run(a.max_requests,a.delay)
