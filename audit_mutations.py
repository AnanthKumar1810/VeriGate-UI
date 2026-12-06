import copy,json,tempfile
from pathlib import Path
from unittest.mock import patch
from verigate.core import answer
from verigate.pipeline import generate,validate_triplet
from export_public import validate_public

def audit():
    results=[]
    def detect(category,i,operation):
        try:operation();caught=False
        except ValueError:caught=True
        results.append(dict(category=category,mutation=i,caught=caught))
    with tempfile.TemporaryDirectory() as d:
        p=Path(d);generate(p,count=12)
        rows=list(map(json.loads,(p/'private.jsonl').read_text().splitlines()))
        for r in rows:r['html']=(p/r['html_file']).read_text()
        for i in range(5):
            triple=copy.deepcopy(rows[(i//3)*3:(i//3)*3+3]);triple[i%3]['answer']=not triple[i%3]['answer']
            detect('label',i,lambda:validate_triplet(triple))
        for i in range(5):
            triple=copy.deepcopy(rows[:3])
            if i==0:triple[1]['question']+=' different'
            if i==1:triple[1]['state']['banner']='success'
            if i==2:triple[2]['state']['approval']=not triple[2]['state']['approval']
            if i==3:triple[1]['answer']=triple[0]['answer']
            if i==4:triple[0]['variant']='semantic'
            detect('twin',i,lambda:validate_triplet(triple))
        for i,key in enumerate(('answer','state','variant','group','reference_answer')):
            task={'task_id':'vg_'+'a'*24,'image_path':'images/vg_'+'a'*24+'.png','question':'Q','answer_format':'YES_OR_NO',key:'private'}
            detect('leakage',i,lambda:validate_public([task]))
        mutants=[lambda s:s.approval,lambda s:s.security,lambda s:s.banner=='success',
                 lambda s:s.approval and s.security and s.environment=='production',lambda s:s.executed]
        for i,mutant in enumerate(mutants):
            def operation():
                with patch('verigate.pipeline.answer',side_effect=lambda s,q:mutant(s) if q=='eligible' else answer(s,q)):
                    generate(p,count=12)
            detect('rule',i,operation)
    browser=json.loads(Path('browser-mutation-report.json').read_text())
    results+=browser
    report={'mutants':len(results),'caught':sum(x['caught'] for x in results),'results':results}
    Path('mutation-report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
    if report['caught']!=report['mutants']:raise SystemExit(1)
if __name__=='__main__':audit()
