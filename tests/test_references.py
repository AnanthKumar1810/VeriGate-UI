import ast,json,unittest
from pathlib import Path
from verigate.core import State,answer
from verigate.render import visible_facts
from verigate.oracle import decide

class ReferenceTests(unittest.TestCase):
    def test_fifteen_handwritten_cases_both_domains(self):
        # approval, security, environment, executed, artifact, question, expected
        fixtures=[
            (False,False,'staging',False,False,'eligible',False),
            (True,False,'production',True,True,'eligible',False),
            (False,True,'staging',False,False,'eligible',False),
            (True,True,'staging',False,False,'eligible',True),
            (True,True,'production',True,True,'eligible',True),
            (True,True,'production',False,False,'executed',False),
            (False,False,'staging',True,False,'executed',True),
            (True,False,'production',True,True,'executed',True),
            (False,True,'staging',False,False,'executed',False),
            (False,False,'production',True,True,'completed',True),
            (True,True,'staging',True,True,'completed',False),
            (True,True,'production',True,False,'completed',False),
            (True,True,'production',False,False,'completed',False),
            (True,True,'production',True,True,'completed',True),
            (False,True,'staging',True,True,'completed',False)]
        for domain in ('cloud','finance'):
            for a,b,e,x,r,q,truth in fixtures:
                state=State(domain,'TARGET-1',a,b,e,x,r,'success')
                with self.subTest(domain=domain,fixture=(a,b,e,x,r,q)):
                    self.assertEqual(answer(state,q),truth)
                    self.assertEqual(decide(visible_facts(state),q,domain),truth)

    def test_strict_state(self):
        with self.assertRaises(TypeError):State('cloud','R',1,True,'staging',False,False)
        with self.assertRaises(ValueError):State('cloud','R',True,True,'staging',False,True)

    def test_oracle_import_isolation(self):
        tree=ast.parse(Path('verigate/oracle.py').read_text())
        modules=[n.module for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)]
        modules.extend(alias.name for n in ast.walk(tree) if isinstance(n,ast.Import) for alias in n.names)
        self.assertFalse(any(x and ('core' in x or 'pipeline' in x or 'render' in x) for x in modules))

    def test_actual_browser_facts_match_oracle(self):
        path=Path('visual-layout-audit.json')
        if not path.exists():self.skipTest('run node audit-visuals.js')
        rows={}
        for name in ('dataset','dataset-cloud-completed','dataset-finance-eligible','dataset-finance-completed'):
            rows.update({r['id']:r for r in map(json.loads,(Path(name)/'private.jsonl').read_text().splitlines())})
        audit=json.loads(path.read_text());self.assertEqual(len(audit),144)
        for item in audit:
            r=rows[item['id']];facts={f['label']:f['value'] for f in item['facts']}
            self.assertEqual(decide(facts,r['question_type'],r['domain']),r['answer'])
