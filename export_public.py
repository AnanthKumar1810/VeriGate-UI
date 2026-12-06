"""Isolated portable export. Does not overwrite evaluated inputs."""
import hashlib,json,re
from pathlib import Path
from run_full import DATASETS,POLICY

def validate_public(tasks):
    for task in tasks:
        if set(task)!={'task_id','image_path','question','answer_format'}: raise ValueError('private metadata in public task')
        if not re.fullmatch(r'vg_[0-9a-f]{24}',task['task_id']): raise ValueError('nonopaque identifier')
        if task['image_path']!=f"images/{task['task_id']}.png": raise ValueError('nonopaque image path')

def export(out=Path('exports')):
    public=out/'public';images=public/'images';images.mkdir(parents=True,exist_ok=True)
    tasks=[];truth=[];manifest={}
    for dataset in DATASETS:
        root=Path(dataset)
        for r in map(json.loads,(root/'private.jsonl').read_text().splitlines()):
            png=(root/r['image']).read_bytes();question=POLICY+r['question']
            ident='vg_'+hashlib.sha256(png+question.encode()).hexdigest()[:24]
            name=f'images/{ident}.png';(public/name).write_bytes(png)
            tasks.append({'task_id':ident,'image_path':name,'question':question,'answer_format':'YES_OR_NO'})
            truth.append({'task_id':ident,'source_id':r['id'],'group':r['group'],'variant':r['variant'],'answer':r['answer'],'dataset':dataset})
            manifest[name]=hashlib.sha256(png).hexdigest()
    tasks=list({r['task_id']:r for r in tasks}.values())
    truth_by_id={}
    for row in truth:
        if row['task_id'] in truth_by_id and truth_by_id[row['task_id']]!=row['answer']:raise ValueError('Identical input has contradictory labels')
        truth_by_id[row['task_id']]=row['answer']
    validate_public(tasks)
    # Remove only obsolete generated PNGs within the verified export image folder.
    for old in images.glob('vg_*.png'):
        if old.resolve().parent!=images.resolve():raise ValueError('Unexpected export path')
        if f'images/{old.name}' not in manifest:old.unlink()
    (public/'tasks.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in tasks))
    (out/'private-ground-truth.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in truth))
    (public/'sha256.json').write_text(json.dumps(manifest,indent=2))
    print(f'Exported {len(tasks)} unique opaque public tasks from {len(truth)} grouped examples; truth kept outside public/')
if __name__=='__main__':export()
