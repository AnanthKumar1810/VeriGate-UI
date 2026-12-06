"""Independent visible-fact oracle. Deliberately no core/policy import."""
import json
from pathlib import Path


def evaluate_rule(rule, facts, domain):
    if set(rule)=={'all'}: return all(evaluate_rule(r,facts,domain) for r in rule['all'])
    if set(rule)=={'eq'}:
        key,value=rule['eq']
        if key=='$record': key='Deployment record' if domain=='cloud' else 'Payment receipt'
        return facts[key]==value
    raise ValueError('unsupported rule')


def decide(facts: dict[str, str], question: str, domain: str) -> bool:
    required = {'Target', 'Approval', 'Security', 'Environment', 'Execution', 'Activity banner',
                'Deployment record' if domain == 'cloud' else 'Payment receipt'}
    if set(facts) != required or not facts['Target']:
        raise ValueError('incomplete or leaked visible facts')
    rules=json.loads((Path(__file__).resolve().parent.parent/'configs/oracle-rules.json').read_text())
    if question not in rules: raise ValueError('unknown question')
    return evaluate_rule(rules[question],facts,domain)
