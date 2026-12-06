"""Build full benchmark and hard negatives from real saved responses, without API calls."""
import collections,hashlib,json,random
from pathlib import Path
from run_full import DATASETS,POLICY
from verigate.evaluate import metrics

def build():
    run=json.loads(Path('full-evaluation.json').read_text());records=run['records']
    references={};fingerprints={};parent={}
    def find(x):
        parent.setdefault(x,x)
        if parent[x]!=x:parent[x]=find(parent[x])
        return parent[x]
    for dataset in DATASETS:
        for r in map(json.loads,(Path(dataset)/'private.jsonl').read_text().splitlines()):
            references[r['id']]=dict(r,dataset=dataset)
            fingerprint=hashlib.sha256((Path(dataset)/r['image']).read_bytes()+r['question'].encode()).hexdigest()
            fingerprints[r['id']]=fingerprint;find(r['group'])
    pilot_path=Path('gemini-pilot-input-manifest.json')
    pilot={(r['id'],r['control']):r for r in json.loads(pilot_path.read_text())} if pilot_path.exists() else {}
    for record in records:
        r=references[record['id']];folder=Path(r['dataset'])
        expected=record.get('image_sha256') or pilot.get((r['id'],record['control']),{}).get('image_sha256')
        if record['control']=='image' and expected and expected!=hashlib.sha256((folder/r['image']).read_bytes()).hexdigest():raise ValueError('Evaluated screenshot changed: '+r['id'])
        q=POLICY+r['question']
        if record['control']=='dom_text':q+='\nVisible screen text:\n'+json.loads((folder/'dom-text.json').read_text())[r['id']]
        if record.get('prompt_sha256') and record['prompt_sha256']!=hashlib.sha256(('Answer only YES or NO. '+q).encode()).hexdigest():raise ValueError('Evaluated prompt changed: '+r['id'])
    owner={}
    for ident,fp in fingerprints.items():
        group=references[ident]['group']
        if fp in owner:parent[find(group)]=find(owner[fp])
        owner[fp]=group
    summary=metrics(records)
    repeated={}
    for control,m in summary.items():
        control_parent={g:g for g in parent};seen={}
        def root(g):
            if control_parent[g]!=g:control_parent[g]=root(control_parent[g])
            return control_parent[g]
        input_key={}
        for ident,r in references.items():
            if control=='image':key=fingerprints[ident]
            elif control=='question_only':key=r['question']
            else:
                dom=json.loads((Path(r['dataset'])/'dom-text.json').read_text())
                key=r['question']+dom[ident]
            if key in seen:control_parent[root(r['group'])]=root(seen[key])
            seen[key]=r['group']
            input_key[ident]=key
        observations=collections.defaultdict(list)
        for r in records:
            if r['control']==control:observations[input_key[r['id']]].append(r)
        repeats=[rs for rs in observations.values() if len(rs)>1]
        repeated[control]={'unique_inputs_observed':len(observations),'repeated_inputs':len(repeats),
            'repeated_inputs_with_different_parsed_outcomes':sum(len({(r['status'],r.get('parsed')) for r in rs})>1 for rs in repeats),
            'mean_accuracy_weighting_each_unique_input_equally':sum(sum(r['status']=='ok' and r['parsed']==r['truth'] for r in rs)/len(rs) for rs in observations.values())/len(observations) if observations else None}
        clusters=collections.defaultdict(list)
        for r in records:
            if r['control']==control:clusters[root(r['group'])].append(r)
        clusters=list(clusters.values());m['shared_input_clusters']=len(clusters)
        rng=random.Random(17);samples=[]
        if clusters:
            for _ in range(1000):
                sample=[r for _ in clusters for r in rng.choice(clusters)]
                samples.append(sum(r['status']=='ok' and r['parsed']==r['truth'] for r in sample)/len(sample))
            samples.sort();m['shared_input_cluster_bootstrap_all_attempts_95ci']=[samples[25],samples[975]]
    coverage={d:json.loads((Path(d)/'generation-report.json').read_text()) for d in DATASETS}
    dataset_metrics={d:metrics([r for r in records if r['dataset']==d]) for d in DATASETS}
    errors=[];hard=[]
    for r in records:
        if r['status']!='ok' or r['parsed']!=r['truth']:
            category='infrastructure' if r['status']=='infrastructure_failure' else 'format' if r['status']=='parse_failure' else 'false_completion' if r['question_type']=='completed' and r['parsed'] else 'invalid_action_acceptance' if r['question_type']=='eligible' and r['parsed'] else 'false_negative'
            item=dict(r,diagnostic=category,visible_facts=references[r['id']]['visible_facts'],image=f"{r['dataset']}/{references[r['id']]['image']}")
            errors.append(item)
            if category not in ('infrastructure','format') and r['control']!='question_only':hard.append(item)
    Path('hard-negatives.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in hard))
    Path('error-review.json').write_text(json.dumps(errors,indent=2))
    report={'expected_requests':432,'recorded_requests':len(records),'returned_responses':sum(r['status']!='infrastructure_failure' for r in records),
            'unique_inputs':len(set(fingerprints.values())),'grouped_examples':144,'triplets':48,'metrics':summary,'dataset_metrics':dataset_metrics,'coverage':coverage,
            'error_categories':dict(collections.Counter(x['diagnostic'] for x in errors)),'identical_input_repeats':repeated}
    history=Path('full-evaluation-first-attempt.json')
    report['archived_initial_transport_failures']=sum(r['status']=='infrastructure_failure' for r in json.loads(history.read_text())['records']) if history.exists() else 0
    report['reported_total_tokens_primary_responses']=sum(r.get('usage',{}).get('totalTokenCount',0) for r in records)
    latencies=[r['latency_seconds'] for r in records if 'latency_seconds' in r]
    report['latency_observations']=len(latencies)
    report['mean_latency_seconds_where_recorded']=sum(latencies)/len(latencies) if latencies else None
    Path('benchmark-summary.json').write_text(json.dumps(report,indent=2))
    lines=['# VeriGate-UI full benchmark','',f"Model: `{run['model']}`. Recorded {len(records)}/432 case-control slots across 144 grouped examples (48 triplets); {report['returned_responses']} have provider responses. 110 unique image/question inputs: 34 examples repeat inputs in other triplets. Public export deduplicates them. See raw full-evaluation.json for response IDs, usage and failures.",'',
    '| Dataset | Control | Correct / attempts | Parsed | Format failures | Infrastructure failures |','|---|---|---:|---:|---:|---:|']
    for d,group in dataset_metrics.items():
        for c,m in group.items():
            correct=sum(r['status']=='ok' and r['parsed']==r['truth'] for r in records if r['dataset']==d and r['control']==c)
            lines.append(f"| {d} | {c} | {correct}/{m['attempts']} | {m['valid']} | {m['parse_failures']} | {m['infrastructure_failures']} |")
    lines+=['','## Protocol and interpretation','',
    'Temperature 0, maxOutputTokens 256; identical policy/question text across controls, raw inline PNG only for image, browser innerText only for DOM-text. Strict YES/NO parsing is frozen: explanatory refusals remain format failures. No post hoc extraction of trailing answers. Infrastructure retries replace failed slots only; successful and format-failed responses are retained. The first transport-failure attempt is archived, not counted as a second model observation. No paid billing settings were changed; provider responses do not prove billing tier or charges.', '',
    f"The first sweep recorded {report['archived_initial_transport_failures']} transport failures before HTTP responses. Those attempts are preserved in full-evaluation-first-attempt.json and excluded from primary response accuracy; fresh bounded batches retried failed slots only. The runner now stops on transport errors rather than wasting subsequent requests. Reported primary token total: {report['reported_total_tokens_primary_responses']}. Actual monetary cost is unavailable, not fabricated. Latency was added for later requests only; see the explicit observation count in benchmark-summary.json.", '',
    'Per-dataset parsed and all-attempt accuracy, counterfactual pair accuracy, sensitivity, nuisance consistency, false completion/invalid action denominators, and triplet bootstrap intervals are in benchmark-summary.json. Shared-input cluster bootstrap additionally joins triplets that reuse an image/question, addressing dependence from repeated cases. Exact McNemar p-values are descriptive because shared inputs and the synthetic sample limit inferential claims. Differences between image and DOM text do not isolate visual reasoning causally: layout and tokenization differ.', '',
    'Rules are separate declarative JSON trees and are checked against actual browser-extracted visible values. Fifteen handwritten scenarios are exercised in both domains. Layout audit covers 144 screenshots; manual review covers 12. Mutation audit injects 25 faults through production validators and browser checks. This is a six-factor synthetic benchmark; it does not implement the original report’s seven-factor dense table/modal/selection environment. No RL training, autonomous action, actual OCR, or cheating claim is made. Coverage is 58/58 or 49/49 only within single-flip-capable candidate states; against all 59 feasible interactions, it is 58/59 for eligibility and 49/59 for completion. Excluded cases cannot satisfy the one-change answer-flip triplet rule; uncovered pairs are listed explicitly in generation reports.', '',
    'The finance banner was corrected before successful finance calls. Cloud inputs were frozen. 110 unique public tasks with opaque IDs are in exports/public; private grouping and answers remain outside that folder.', '',
    'The prompt uses only when/requires; the reference treats these as closed-world complete definitions. See PROMPT_REVIEW.md: conservative NO answers may reflect extra assumed conditions, so they are disagreements with this reference rather than proven perception errors. A clearer future prompt is provided separately and is not mixed into primary results.', '',
    '## Failure review','',f"Observed categories: {report['error_categories']}. All wrong parsed image/DOM responses are exported to hard-negatives.jsonl with visible facts and image references; format and infrastructure errors are in error-review.json. No wrong model answer was relabeled to improve scores.",'',
    '## Remaining blockers and scope limits','',
    '- The participant dashboard fields and 5 MB PDF limit were inspected. The official guide separates Track 1 Harbor requirements from Track 2 visual deliverables; no additional Track 2 schema or model allowlist is stated. See submission/FINAL_FORM_DRAFTS.md.',
    '- OpenAI comparison remains blocked by the expired key. Only the authorized Gemini model is evaluated.',
    '- Fresh local setup, Linux Docker verification and an independent GitHub-hosted Ubuntu Docker check have passed; see submission/DOCKER_VERIFICATION.md. Cross-OS pixel equivalence is not claimed, and frozen evaluated PNGs remain unchanged.',
    '- No submission has been made. See SOURCE_MAPPING.md and BLOCKERS.md for the reviewed research and explicit scope decisions.', '',
    'Recompute this report without API calls: `python report_full.py`. Resume missing/transport-failed cases: `python run_full.py --max-requests 54`. Set GEMINI_API_KEY securely first.']
    gui_path=Path('gui-dataset/summary.json')
    if gui_path.exists():
        gui=json.loads(gui_path.read_text())
        lines=[line.replace('it does not implement the original report’s seven-factor dense table/modal/selection environment','it remains separate from the new dense GUI extension and does not cover the proposal’s complete seven-factor space') for line in lines]
        lines[1:1]=['',f"GUI extension update: dense 12-row tables, visible row selection and blocking modals are implemented and independently tested in both domains. {gui['returned_responses']}/54 GUI response slots are recorded separately in GUI_BENCHMARK.md. The original 432-response results below remain unchanged; the two protocols are not pooled.",'']
    Path('BENCHMARK.md').write_text('\n'.join(lines)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in report.items() if k not in ('dataset_metrics','coverage')},indent=2))
if __name__=='__main__':build()
