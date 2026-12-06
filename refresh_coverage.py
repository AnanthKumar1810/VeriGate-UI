import json
from pathlib import Path
from run_full import DATASETS
from verigate.core import State,configurations,coverage
for name in DATASETS:
    root=Path(name);rows=list(map(json.loads,(root/'private.jsonl').read_text().splitlines()))
    report=json.loads((root/'generation-report.json').read_text())
    report['pairwise_all_feasible_states']=coverage([State(**r['state']) for r in rows],configurations(report['domain']))
    (root/'generation-report.json').write_text(json.dumps(report,indent=2))
    print(name,report['pairwise_all_feasible_states'])
