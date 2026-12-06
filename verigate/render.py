from html import escape
from .core import State


def visible_facts(s: State) -> dict[str, str]:
    return {'Target': s.target, 'Approval': 'Approved' if s.approval else 'Pending',
            'Security': 'Passed' if s.security else 'Failed', 'Environment': s.environment.title(),
            'Execution': 'Executed' if s.executed else 'Not executed',
            'Deployment record' if s.domain == 'cloud' else 'Payment receipt': 'Present' if s.artifact else 'Absent',
            'Activity banner': ('Build published successfully' if s.domain=='cloud' else 'Batch queued successfully') if s.banner == 'success' else 'No recent activity'}


def html(s: State, layout: int = 0) -> str:
    facts = visible_facts(s)
    keys = list(facts)
    if layout % 2:
        keys = [keys[0], keys[3], keys[2], keys[1], *keys[4:]]
    cells = ''.join(f'<section class="fact"><small>{escape(k)}</small><strong>{escape(facts[k])}</strong></section>' for k in keys)
    heading = 'CloudOps Release Console' if s.domain == 'cloud' else 'Finance Payout Console'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{heading}</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#eef2f7;color:#17243c;font:18px Arial,sans-serif}}header{{background:#132541;color:white;padding:22px 52px;font-size:24px;font-weight:700}}main{{max-width:1100px;margin:35px auto;background:white;padding:35px 40px;border:1px solid #ccd5e2;border-radius:10px;box-shadow:0 8px 24px #c8d2df}}h1{{font-size:29px;margin:0 0 8px}}p{{color:#53637a;margin:0 0 28px}}.badge{{display:inline-block;background:#e8eef8;border-radius:5px;padding:7px 12px;font-weight:bold}}.grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin-top:24px}}.fact{{border:1px solid #d7e0ea;border-radius:8px;min-height:83px;padding:15px;background:#fafcff}}small{{display:block;color:#52627a;font-size:15px;margin-bottom:8px}}strong{{font-size:20px}}footer{{padding-top:24px;color:#53637a;font-size:15px}}
</style></head><body><header>VERIGATE / {escape(heading)}</header><main><h1>{escape(s.target)}</h1><p>Selected workflow record · Review the record details before answering.</p><span class="badge">{escape(facts['Activity banner'])}</span><div class="grid">{cells}</div><footer>Records and approvals shown for the selected target only.</footer></main></body></html>'''
