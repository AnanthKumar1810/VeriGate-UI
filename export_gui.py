import hashlib,json
from pathlib import Path
from export_public import validate_public

def export():
    folder=Path('gui-dataset');out=Path('gui-exports');public=out/'public';images=public/'images';images.mkdir(parents=True,exist_ok=True)
    tasks=[];truth=[];manifest={}
    for row in map(json.loads,(folder/'private.jsonl').read_text().splitlines()):
        data=(folder/row['image']).read_bytes();q=row['policy']+'\n'+row['question']
        ident='vg_'+hashlib.sha256(data+q.encode()).hexdigest()[:24];name='images/'+ident+'.png'
        (public/name).write_bytes(data);manifest[name]=hashlib.sha256(data).hexdigest()
        tasks.append(dict(task_id=ident,image_path=name,question=q,answer_format='YES_OR_NO'))
        truth.append(dict(task_id=ident,source_id=row['id'],answer=row['answer'],variant=row['variant'],group=row['group']))
    validate_public(tasks)
    for old in images.glob('vg_*.png'):
        if old.resolve().parent!=images.resolve():raise ValueError('unexpected export path')
        if 'images/'+old.name not in manifest:old.unlink()
    (public/'tasks.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in tasks))
    (public/'sha256.json').write_text(json.dumps(manifest,indent=2))
    (out/'private-ground-truth.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in truth))
    print('Exported 18 opaque GUI public tasks, answers kept separately')
if __name__=='__main__':export()
