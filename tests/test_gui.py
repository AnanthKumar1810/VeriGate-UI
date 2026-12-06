import ast,json,unittest
from dataclasses import replace
from pathlib import Path
from verigate.gui import Row,GUIState,seed,twin,verdict,question,render
from verigate.gui_oracle import decide

class GUITests(unittest.TestCase):
    def test_twins_balanced_and_minimal(self):
        bases=[]
        for domain in ('cloud','finance'):
            for family in ('dense','selection','modal'):
                s=seed(domain,family);t,_=twin(s);bases.append(verdict(s))
                self.assertNotEqual(verdict(s),verdict(t));self.assertEqual(question(s),question(t))
                self.assertEqual(len(s.rows),12)
                if family=='dense':self.assertEqual(sum(a!=b for a,b in zip(s.rows,t.rows)),1)
                else:self.assertEqual(s.rows,t.rows)
        self.assertEqual(sum(bases),3)

    def test_wrong_row_and_multiple_blockers(self):
        s=seed('cloud','selection');wrong=replace(s,selected_id=s.rows[2].id)
        self.assertFalse(verdict(wrong))
        rows=tuple(replace(r,approval=False,security=False) if r.id==s.target else r for r in s.rows)
        blocked=replace(s,rows=rows);self.assertFalse(verdict(blocked));self.assertFalse(verdict(twin(blocked)[0]))
        with self.assertRaises(ValueError):replace(s,target='missing')
        with self.assertRaises(ValueError):replace(s,rows=s.rows[:-1]+(s.rows[0],))
        dense=twin(seed('cloud','dense'))[0]
        self.assertTrue(verdict(replace(dense,selected_id=dense.rows[2].id,rows=tuple(reversed(dense.rows)))))

    def test_handwritten_oracle_boundaries(self):
        f={'target':'R','rows':[{'id':'R','approval':'Approved','security':'Passed'},{'id':'D','approval':'Approved','security':'Passed'}],
           'marked_id':'D','blocking_dialog':False,'primary_hit':True,'disabled':False}
        self.assertTrue(decide(f,'dense'));self.assertFalse(decide(f,'selection'));self.assertFalse(decide(f,'modal'))
        f['marked_id']='R';self.assertTrue(decide(f,'selection'));self.assertTrue(decide(f,'modal'))
        f['blocking_dialog']=True;f['primary_hit']=False;self.assertFalse(decide(f,'modal'))

    def test_browser_oracle_and_dom_selection_control(self):
        p=Path('gui-dataset/audit.json')
        if not p.exists():self.skipTest('run node render-gui.js')
        private={r['id']:r for r in map(json.loads,Path('gui-dataset/private.jsonl').read_text().splitlines())}
        for item in json.loads(p.read_text()):
            r=private[item['id']];self.assertEqual(decide(item['facts'],r['family']),r['answer'])
        text=json.loads(Path('gui-dataset/dom-text.json').read_text())
        for domain in ('cloud','finance'):
            self.assertEqual(text[f'gui-{domain}-selection-base'],text[f'gui-{domain}-selection-semantic'])

    def test_oracle_import_isolation(self):
        tree=ast.parse(Path('verigate/gui_oracle.py').read_text())
        self.assertFalse(any(isinstance(n,(ast.Import,ast.ImportFrom)) for n in ast.walk(tree)))

    def test_model_control_prompts_are_unchanged_within_triplets(self):
        path=Path('gui-dataset/evaluation.json')
        if not path.exists():self.skipTest('no GUI model run')
        groups={}
        for r in json.loads(path.read_text())['records']:
            if r['control']=='question_only':groups.setdefault(r['group'],set()).add(r['prompt_sha256'])
        self.assertTrue(all(len(values)==1 for values in groups.values()))
