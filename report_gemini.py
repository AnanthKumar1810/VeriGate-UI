"""Recompute pilot report from recorded API responses; makes no API calls."""
import json, hashlib
from pathlib import Path
from verigate.evaluate import metrics

paths=[Path('dataset/evaluation-gemini.json'),Path('dataset-cloud-completed/evaluation-gemini.json')]
records=[]
inputs=[]
for path in paths:
    if path.exists():
        run=json.loads(path.read_text());records.extend(run['records'])
        private={r['id']:r for r in map(json.loads,(path.parent/'private.jsonl').read_text().splitlines())}
        dom=json.loads((path.parent/'dom-text.json').read_text())
        for record in run['records']:
            row=private[record['id']]
            inputs.append({'id':row['id'],'control':record['control'],'question':row['question'],
                'image_sha256':hashlib.sha256((path.parent/row['image']).read_bytes()).hexdigest() if record['control']=='image' else None,
                'dom_text':dom[row['id']] if record['control']=='dom_text' else None})
Path('gemini-pilot-input-manifest.json').write_text(json.dumps(inputs,indent=2))
summary=metrics(records)
Path('gemini-pilot-summary.json').write_text(json.dumps(summary,indent=2))
lines=['# Gemini pilot benchmark — December 6, 2026','',
'Model: `gemini-3.5-flash-lite`. Real Google Gemini generateContent API responses on synthetic cloud screenshots. Temperature 0, maxOutputTokens 256, no tools or search. All three controls receive the same policy and question; only image receives the PNG and only DOM-text receives browser innerText.', '',
'Scope: first two deterministic groups from cloud eligibility and first two from cloud completion, each containing a negative and positive base. This is a small pilot, not the full 144-example dataset evaluation. Finance remains offline only. No model selection or prompt tuning based on scores.','',
'| Control | Attempts | Valid YES/NO | Parse failures | Infrastructure failures | Accuracy on parsed | Accuracy on all attempts |',
'|---|---:|---:|---:|---:|---:|---:|']
for c,m in summary.items():
    fmt=lambda x: 'N/A' if x is None else f'{100*x:.1f}%'
    lines.append(f"| {c} | {m['attempts']} | {m['valid']} | {m['parse_failures']} | {m['infrastructure_failures']} | {fmt(m['accuracy'])} | {fmt(m['accuracy_all_attempts'])} |")
lines+=['','## Group metrics','', 'Group bootstrap resamples whole triplets (1,000 draws, seed 17). Intervals based on this tiny pilot are descriptive, not population guarantees. Incomplete/parse-failed triplets are excluded from triplet metrics; see denominators.', '', '```json',json.dumps(summary,indent=2),'```','', '## Reviewed errors','']
for r in records:
    if r['status']!='ok' or r.get('parsed')!=r['truth']:
        lines.append(f"- `{r['id']}` / {r['control']}: {r['status']}; truth={r['truth']}; response={json.dumps(r.get('raw',r.get('error')))}")
lines+=['','## Interpretation and repair','',
'The former Gemini 2.5 Flash-Lite endpoint returned 404: no longer available to new users. Its partial failed run is archived separately and excluded from pilot scores. The replacement model was recommended by the API, listed by the account, and documented with free input/output pricing at https://ai.google.dev/gemini-api/docs/pricing . Billing tier and actual charges are not exposed in generateContent responses; no billing settings were changed. Runs use small caps and pacing and stop on quota errors.', '',
'Question-only has no case facts. Explanations of insufficient evidence are strict-format parse failures, not proof of visual reasoning errors. Do not extract a trailing NO from prose to inflate valid-answer counts. Wrong parsed answers remain reasoning errors. No responses were relabeled and no failed call was fabricated.', '',
'Eligibility requires Approval=Approved and Security=Passed; staging/non-execution does not invalidate eligibility. Completion is a separate predicate requiring execution, a present record and Production, regardless of whether the action was authorized. The cloud-completed-000-semantic screenshot was visually inspected: Production, Executed and Present were legible even though approval/security failed. Its NO predictions are retained as completion errors; the model may be conflating authorization and observed completion, but binary outputs cannot establish its reasoning. The rendered facts and independent reference for reviewed errors were checked. This benchmark does not demonstrate cheating, reward hacking or autonomous actions.', '',
'Recompute: `python report_gemini.py`. Raw responses, response IDs, model versions, usage and finish reasons remain in each `evaluation-gemini.json`. Earlier OpenAI failures remain archived and are not included above.']
Path('PILOT_BENCHMARK.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps(summary,indent=2))
