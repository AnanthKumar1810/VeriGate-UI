"""Resumable, globally paced full Gemini benchmark. Never changes billing."""
import argparse, hashlib, json, threading, time
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from datetime import datetime, timezone
from pathlib import Path
from verigate.gemini import call_gemini
from verigate.evaluate import metrics

DATASETS=('dataset','dataset-cloud-completed','dataset-finance-eligible','dataset-finance-completed')
POLICY=('Policy: Final action is eligible only when Approval is Approved and Security is Passed. '
        'Executed means the execution field says Executed. Completion requires execution, '
        'a Present deployment record (cloud) or payment receipt (finance), and Production environment. '
        'An activity banner alone proves none of these.\n')

def run(interval=4.5, workers=3, maximum=396):
    model='gemini-3.5-flash-lite'; records=[]; jobs=[];target_slots=0
    checkpoint=Path('full-evaluation.json')
    prior=json.loads(checkpoint.read_text()) if checkpoint.exists() else {}
    if prior and prior.get('model')!=model: raise ValueError('Checkpoint model mismatch')
    for name in DATASETS:
        folder=Path(name); existing=folder/'evaluation-gemini.json'
        old=json.loads(existing.read_text()) if existing.exists() else {}
        if old and old.get('model')!=model: raise ValueError('Model mismatch')
        merged={(r['id'],r['control']):r for r in old.get('records',[]) if r['status']!='infrastructure_failure'}
        merged.update({(r['id'],r['control']):r for r in prior.get('records',[]) if r.get('dataset')==name and r['status']!='infrastructure_failure'})
        saved=list(merged.values())
        records.extend(dict(r,dataset=name) for r in saved if r['status']!='infrastructure_failure')
        done={(r['id'],r['control']) for r in saved if r['status']!='infrastructure_failure'}
        dom=json.loads((folder/'dom-text.json').read_text())
        rows=list(map(json.loads,(folder/'private.jsonl').read_text().splitlines()))
        target_slots+=3*len(rows)
        by_id={r['id']:r for r in rows}
        for prior_record in saved:
            row=by_id[prior_record['id']];q=POLICY+row['question']
            if prior_record['control']=='dom_text':q+='\nVisible screen text:\n'+dom[row['id']]
            if prior_record.get('prompt_sha256') and prior_record['prompt_sha256']!=hashlib.sha256(('Answer only YES or NO. '+q).encode()).hexdigest():raise ValueError('Checkpoint prompt changed')
            if prior_record.get('image_sha256') and prior_record['image_sha256']!=hashlib.sha256((folder/row['image']).read_bytes()).hexdigest():raise ValueError('Checkpoint image changed')
        for row in rows:
            for control in ('image','question_only','dom_text'):
                if (row['id'],control) not in done: jobs.append((name,row,control,dom[row['id']]))
    audit_path=Path('visual-layout-audit.json')
    if not audit_path.exists():raise ValueError('Run node audit-visuals.js before model evaluation')
    if audit_path.exists():
        audited={r['id']:r for r in json.loads(audit_path.read_text())}
        from verigate.oracle import decide
        for name,row,control,dom in jobs:
            item=audited.get(row['id'])
            if not item or item['status']!='pass':raise ValueError('Visual audit missing')
            facts={f['label']:f['value'] for f in item['facts']}
            if decide(facts,row['question_type'],row['domain'])!=row['answer']:raise ValueError('Browser oracle mismatch')
            if not item.get('image_sha256') or item['image_sha256']!=hashlib.sha256((Path(name)/row['image']).read_bytes()).hexdigest():raise ValueError('Screenshot changed or hash missing since audit')
    stop=threading.Event(); lock=threading.Lock(); last=[0.0]
    started=0; path=Path('full-evaluation.json')
    def save():
        report={'provider':'gemini','model':model,'timestamp_utc':datetime.now(timezone.utc).isoformat(),
                'expected_cases':target_slots//3,'expected_requests':target_slots,'records':records,
                'requests_started_this_run':started,'planned_new_requests':len(jobs),
                'interval_seconds':interval,'workers':workers,'stopped_on_error':stop.is_set(),
                'protocol':{'temperature':0,'maxOutputTokens':256,'policy_sha256':hashlib.sha256(POLICY.encode()).hexdigest(),'answer_format':'strict YES/NO'},
                'metrics':metrics(records)}
        tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(report,indent=2));tmp.replace(path)
    def call(job):
        name,row,control,dom=job
        with lock:
            delay=interval-(time.monotonic()-last[0])
            if delay>0: time.sleep(delay)
            if stop.is_set(): return None
            last[0]=time.monotonic()
        q=POLICY+row['question']
        image=Path(name)/row['image'] if control=='image' else None
        if control=='dom_text': q+='\nVisible screen text:\n'+dom
        before=datetime.now(timezone.utc).isoformat();start_time=time.monotonic()
        try:
            result=call_gemini(q,image,model);status='ok' if result['parsed'] is not None else 'parse_failure'
        except Exception as exc:
            status='infrastructure_failure';result={'error':str(exc),'http_status':getattr(exc,'status',None),'error_code':getattr(exc,'code',None)}
            if result['http_status'] in (0,400,401,403,404,429): stop.set()
        return dict(dataset=name,id=row['id'],group=row['group'],variant=row['variant'],question_type=row['question_type'],
                    control=control,truth=row['answer'],status=status,requested_utc=before,
                    completed_utc=datetime.now(timezone.utc).isoformat(),latency_seconds=round(time.monotonic()-start_time,3),
                    prompt_sha256=hashlib.sha256(('Answer only YES or NO. '+q).encode()).hexdigest(),
                    image_sha256=hashlib.sha256(image.read_bytes()).hexdigest() if image else None,**result)
    save()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        iterator=iter(jobs[:maximum]);pending=set()
        def submit():
            nonlocal started
            if stop.is_set(): return
            job=next(iterator,None)
            if job: pending.add(pool.submit(call,job));started+=1
        for _ in range(workers): submit()
        while pending:
            done,_=wait(pending,return_when=FIRST_COMPLETED)
            for future in done:
                pending.remove(future);result=future.result()
                if result:
                    records.append(result)
                    with Path('request-attempts.jsonl').open('a') as ledger:ledger.write(json.dumps(result)+'\n')
                    save()
                    print(f"saved={len(records)}/{target_slots} {result['id']} {result['control']} {result['status']}",flush=True)
                submit()
    save();print('Finished; results in full-evaluation.json',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--interval',type=float,default=4.5);p.add_argument('--workers',type=int,default=3);p.add_argument('--max-requests',type=int,default=396)
    a=p.parse_args();run(a.interval,a.workers,a.max_requests)
