import argparse, json
from pathlib import Path
from .pipeline import generate
from .evaluate import evaluate

def main():
    p=argparse.ArgumentParser(prog='python -m verigate')
    sub=p.add_subparsers(dest='command',required=True)
    g=sub.add_parser('generate');g.add_argument('--out',default='dataset');g.add_argument('--domain',choices=['cloud','finance'],default='cloud');g.add_argument('--question',choices=['eligible','executed','completed'],default='eligible');g.add_argument('--count',type=int,default=12)
    e=sub.add_parser('evaluate');e.add_argument('--dataset',default='dataset');e.add_argument('--model',required=True);e.add_argument('--limit',type=int)
    e.add_argument('--provider',choices=['openai','gemini'],default='openai');e.add_argument('--delay',type=float,default=0)
    a=p.parse_args()
    result=generate(Path(a.out),a.domain,a.question,a.count) if a.command=='generate' else evaluate(Path(a.dataset),a.model,a.limit,a.provider,a.delay)
    print(json.dumps({k:v for k,v in result.items() if k!='records'},indent=2))
if __name__=='__main__': main()
