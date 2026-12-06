"""One-command offline verification. Never calls a model API."""
import argparse,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
from run_full import DATASETS
from verigate.pipeline import generate
from export_public import export

def main(render=False):
    with tempfile.TemporaryDirectory() as d:
        for dataset in DATASETS:
            report=json.loads((Path(dataset)/'generation-report.json').read_text())
            out=Path(d)/dataset;generate(out,report['domain'],report['question_type'],report['groups'])
            for name in ('public.jsonl','private.jsonl'):
                expected=(Path(dataset)/name).read_text();actual=(out/name).read_text()
                if expected!=actual:raise RuntimeError('regeneration mismatch '+dataset+'/'+name)
        if Path('gui-dataset/private.jsonl').exists():
            from verigate.gui import generate as generate_gui
            generate_gui(Path(d)/'gui-dataset')
            for name in ('public.jsonl','private.jsonl'):
                if (Path('gui-dataset')/name).read_text()!=(Path(d)/'gui-dataset'/name).read_text():raise RuntimeError('GUI regeneration mismatch')
        if render:
            project=Path.cwd()
            for dataset in DATASETS:subprocess.run(['node',str(project/'render-screenshots.js'),str(Path(d)/dataset)],check=True)
            subprocess.run(['node',str(project/'audit-visuals.js')],cwd=d,check=True)
            subprocess.run(['node',str(project/'audit-mutations.js')],cwd=d,check=True)
            if (Path(d)/'gui-dataset').exists():
                subprocess.run(['node',str(project/'render-gui.js')],cwd=d,check=True)
                subprocess.run(['node',str(project/'audit-gui-mutations.js')],cwd=d,check=True)
    subprocess.run([sys.executable,'audit_mutations.py'],check=True)
    subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],check=True)
    export()
    if Path('gui-dataset/private.jsonl').exists():
        from export_gui import export as export_gui
        export_gui()
    print('Offline verification passed: deterministic manifests, tests, mutation audit and public export')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--render',action='store_true');a=p.parse_args();main(a.render)
