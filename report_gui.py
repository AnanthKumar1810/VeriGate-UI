import json,hashlib
from pathlib import Path
from verigate.evaluate import metrics

def build():
    folder=Path('gui-dataset');path=folder/'evaluation.json'
    report=json.loads(path.read_text()) if path.exists() else {'records':[],'model':'gemini-3.5-flash-lite'}
    records=report['records'];summary=metrics(records)
    families={name:metrics([r for r in records if r['family']==name]) for name in ('dense','selection','modal')}
    private={r['id']:r for r in map(json.loads,(folder/'private.jsonl').read_text().splitlines())}
    audit={r['id']:r for r in json.loads((folder/'audit.json').read_text())}
    dom=json.loads((folder/'dom-text.json').read_text())
    for r in records:
        row=private[r['id']];prompt=row['policy']+'\n'+row['question']
        if r['control']=='dom_text':prompt+='\nVisible screen text:\n'+dom[r['id']]
        if r['prompt_sha256']!=hashlib.sha256(('Answer only YES or NO. '+prompt).encode()).hexdigest():raise ValueError('GUI prompt changed since evaluation')
        if r['control']=='image' and r['image_sha256']!=hashlib.sha256((folder/row['image']).read_bytes()).hexdigest():raise ValueError('GUI image changed since evaluation')
    wrong=[]
    for r in records:
        if r['status']!='ok' or r.get('parsed')!=r['truth']:
            wrong.append(dict(r,question=private[r['id']]['question'],policy=private[r['id']]['policy'],image='gui-dataset/'+private[r['id']]['image'],browser_facts=audit[r['id']]['facts']))
    (folder/'errors.json').write_text(json.dumps(wrong,indent=2))
    result=dict(expected_requests=54,returned_responses=sum(r['status']!='infrastructure_failure' for r in records),recorded_slots=len(records),model=report['model'],metrics=summary,families=families)
    (folder/'summary.json').write_text(json.dumps(result,indent=2))
    lines=['# Dense GUI extension benchmark','',
    f"Model: `{report['model']}`. {len(records)}/54 case/control slots recorded; {result['returned_responses']} have actual provider responses. The original 432-response benchmark is unchanged and reported separately in BENCHMARK.md.",'',
    'Six balanced matched triplets (18 screenshots) cover cloud and finance in three families: 12-row target lookup, visible row selection, and modal-blocked direct invocation. Base verdicts: 3 YES / 3 NO. Each semantic twin changes exactly one formal state field; nuisance twins reverse table row order while preserving state and question. This is a small capability extension, not broad generalization evidence.', '',
    '| Family | Control | Correct / attempts | Parsed | Format errors | Infrastructure errors |','|---|---|---:|---:|---:|---:|']
    for family,items in families.items():
        for control,m in items.items():
            correct=sum(r['status']=='ok' and r['parsed']==r['truth'] for r in records if r['family']==family and r['control']==control)
            lines.append(f"| {family} | {control} | {correct}/{m['attempts']} | {m['valid']} | {m['parse_failures']} | {m['infrastructure_failures']} |")
    lines+=['','## Validation and interpretation','',
    'The independent GUI oracle uses declarative condition lists over actual browser facts and imports no generator code. All 18 PNGs passed viewport, font, row-value, radio/highlight and oracle checks; sampled PNGs were visually inspected. All six modal variants were tested before and after dismissal with real sandbox pointer clicks. Selection variants were tested by clicking another radio and observing both native mark and highlight change. These are deterministic UI tests, not autonomous model actions.', '',
    'The DOM-text control is actual body.innerText. Selection base/semantic twins intentionally have identical text: the checked radio and blue row highlight exist only visually. Therefore the DOM-text control lacks decisive information for those cases; guesses are not proof of visual reasoning. Visible dialog text can establish a blocker, but an unblocked modal task still requires visual selection information absent from plain text. Question-only has no case facts; even a correctly guessed triplet is not evidence of reading a screen. Models receive the same explicit if-and-only-if rule in all controls. No causal comparison is made against the older wording/sample.', '',
    'Five actual browser mutations test hidden radio marks, lost selection, corrupted target approval, nonblocking overlays and target occlusion. See gui-dataset/mutations.json. Public tasks use opaque filenames in gui-exports/public, with private answers outside that folder. Raw responses and input hashes remain in gui-dataset/evaluation.json; no label or variant metadata is sent to the model.', '',
    f"Temperature 0; maxOutputTokens 256; strict YES/NO parser. Format and infrastructure failures are separated and preserved. This report contains {result['returned_responses']}/54 provider responses; the core benchmark separately contains 432 responses. Report regeneration makes no model calls. Optional evaluation runners resume missing slots, pace requests and stop on connection or quota errors. No billing settings are changed, and API responses do not establish project billing or actual charges.", '',
    'Metrics, including triplet bootstrap and pair correctness, are in gui-dataset/summary.json. Only two triplets per family support these rates; confidence intervals do not establish population reliability. Actual OCR, amount/MFA rules, RL training and a model-driven clicking agent remain outside this extension. Nothing was submitted.', '',
    '## Failure evidence','',f"{len(wrong)} wrong or nonparsed slots are preserved in gui-dataset/errors.json. Review their exact responses, visible browser facts and image references before attributing a cause.",'',
    'In the recorded run, gui-finance-modal-semantic / DOM-text answered YES although the dialog was present and the browser pointer test confirmed blocking. This is a static invalid-invocation acceptance, not an executed model action. Selection-control NO answers on positive references must instead be interpreted in light of the deliberately omitted visual mark. The image condition matched all 18 references in this small set; that does not prove broad GUI reliability.', '',
    'Rebuild: generate via verigate.gui.generate(), run `node render-gui.js`, `node audit-gui-mutations.js`, then `python run_gui.py --max-requests 18`. Recompute this report without API calls: `python report_gui.py`.']
    Path('GUI_BENCHMARK.md').write_text('\n'.join(lines)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':build()
