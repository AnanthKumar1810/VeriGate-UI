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
        if render:
            project=Path.cwd()
            for dataset in DATASETS:subprocess.run(['node',str(project/'render-screenshots.js'),str(Path(d)/dataset)],check=True)
            subprocess.run(['node',str(project/'audit-visuals.js')],cwd=d,check=True)
            subprocess.run(['node',str(project/'audit-mutations.js')],cwd=d,check=True)
    subprocess.run([sys.executable,'audit_mutations.py'],check=True)
    subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],check=True)
    export()
    print('Offline verification passed: deterministic manifests, tests, mutation audit and public export')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--render',action='store_true');a=p.parse_args();main(a.render)
