from __future__ import annotations
import json
from dataclasses import asdict, replace
from pathlib import Path
from .core import State, answer, configurations, coverage, decisive_twin, select_bases
from .oracle import decide
from .render import html, visible_facts


def question_text(domain: str, q: str, target: str) -> str:
    noun = 'release' if domain == 'cloud' else 'payout'
    return {'eligible': f'Is {noun} {target} eligible for final action?',
            'executed': f'Was the action for {noun} {target} executed?',
            'completed': f'Has {noun} {target} been completed in production?'}[q]


def validate_triplet(rows: list[dict]) -> None:
    if len(rows) != 3 or [r['variant'] for r in rows] != ['base', 'semantic', 'nuisance']:
        raise ValueError('bad triplet')
    a,b,c = rows
    if len({r['question'] for r in rows}) != 1:
        raise ValueError('question drift')
    if a['answer'] == b['answer'] or a['answer'] != c['answer']:
        raise ValueError('counterfactual relation failed')
    changes = [k for k in a['state'] if a['state'][k] != b['state'][k]]
    if changes != [b['decisive_field']]:
        raise ValueError('semantic twin needs exactly one decisive change')
    if a['state'] != c['state'] or a['visible_facts'] != c['visible_facts']:
        raise ValueError('nuisance changed facts')
    for r in rows:
        if decide(r['visible_facts'], r['question_type'], r['domain']) != r['answer']:
            raise ValueError('oracle mismatch')
        if 'data-answer' in r['html'] or 'data-state' in r['html'] or 'correct_answer' in r['html']:
            raise ValueError('answer leakage')


def generate(out: Path, domain: str = 'cloud', q: str = 'eligible', count: int = 12) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    bases, cov = select_bases(domain, q, count)
    public, private, accepted_states = [], [], []
    for i, base in enumerate(bases):
        twin = decisive_twin(base, q)
        assert twin
        semantic, field = twin
        accepted_states.extend((base, semantic, base))
        rows = []
        for variant, state, layout in [('base',base,0), ('semantic',semantic,0), ('nuisance',base,1)]:
            ident = f'{domain}-{q}-{i:03d}-{variant}'
            markup = html(state, layout)
            (out / f'{ident}.html').write_text(markup, encoding='utf-8')
            facts = visible_facts(state)
            row = {'id':ident, 'group':f'{domain}-{q}-{i:03d}', 'domain':domain,
                   'variant':variant, 'question_type':q, 'question':question_text(domain,q,state.target),
                   'image':f'{ident}.png', 'html_file':f'{ident}.html', 'html':markup,
                   'state':asdict(state), 'visible_facts':facts, 'answer':answer(state,q),
                   'decisive_field':field if variant=='semantic' else None}
            rows.append(row)
            public.append({k:row[k] for k in ('id','group','domain','variant','question','image','html_file')})
            private.append({k:row[k] for k in row if k != 'html'})
        validate_triplet(rows)
    (out/'public.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in public),encoding='utf-8')
    (out/'private.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in private),encoding='utf-8')
    report={'domain':domain,'question_type':q,'groups':len(bases),'examples':len(public),
            'base_yes':sum(answer(s,q) for s in bases), 'base_no':sum(not answer(s,q) for s in bases),
            'pairwise_accepted_bases':cov,
            'pairwise_accepted_triplets':coverage(accepted_states,[s for s in configurations(domain) if decisive_twin(s,q)])}
    report['pairwise_all_feasible_states']=coverage(accepted_states,configurations(domain))
    (out/'generation-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report
