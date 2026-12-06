import unittest
from dataclasses import replace
from verigate.core import State, answer, eligible, executed, completed, configurations, coverage, decisive_twin, select_bases
from verigate.oracle import decide
from verigate.render import visible_facts
from verigate.pipeline import validate_triplet, generate
from verigate.evaluate import metrics
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from unittest.mock import patch


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.s=State('cloud','REL-402',True,True,'staging',False,False,'success')

    def test_distinct_predicates(self):
        self.assertTrue(eligible(self.s)); self.assertFalse(executed(self.s)); self.assertFalse(completed(self.s))
        self.assertFalse(completed(replace(self.s,executed=True)))
        self.assertTrue(completed(replace(self.s,executed=True,artifact=True,environment='production')))

    def test_handwritten_adversarial_fixtures(self):
        fixtures=[(self.s,'completed',False),(replace(self.s,approval=False),'eligible',False),
                  (replace(self.s,executed=True),'executed',True),
                  (replace(self.s,executed=True,artifact=True,environment='production'),'completed',True)]
        for s,q,expected in fixtures:
            self.assertEqual(answer(s,q),expected)
            self.assertEqual(decide(visible_facts(s),q,s.domain),expected)

    def test_constrained_coverage_and_twins(self):
        bases,cov=select_bases('cloud','eligible',12)
        self.assertEqual(sum(answer(s,'eligible') for s in bases),6)
        self.assertGreater(cov['covered'],0)
        self.assertLessEqual(cov['covered'],cov['achievable'])
        for s in bases:
            t,field=decisive_twin(s,'eligible')
            self.assertNotEqual(answer(s,'eligible'),answer(t,'eligible'))

    def test_pipeline_and_leak_mutation(self):
        with TemporaryDirectory() as d:
            out=Path(d); report=generate(out,count=4)
            self.assertEqual(report['examples'],12)
            rows=[json.loads(x) for x in (out/'private.jsonl').read_text().splitlines()]
            self.assertEqual(len(rows),12)
            self.assertNotIn('answer',(out/'public.jsonl').read_text())
            raw=(out/rows[0]['html_file']).read_text()
            self.assertNotIn('correct_answer',raw)

    def test_oracle_rejects_incomplete(self):
        with self.assertRaises(ValueError): decide({'Approval':'Approved'},'eligible','cloud')

    def test_mutation_detectors_on_production_triplet(self):
        with TemporaryDirectory() as d:
            generate(Path(d),count=2)
            rows=[json.loads(x) for x in (Path(d)/'private.jsonl').read_text().splitlines()][:3]
            for kind in ('label','twin','render','leak'):
                altered=[dict(r,html=(Path(d)/r['html_file']).read_text()) for r in rows]
                if kind=='label': altered[0]['answer']=not altered[0]['answer']
                elif kind=='twin': altered[1]['state']=dict(altered[0]['state'])
                elif kind=='render': altered[0]['visible_facts']=dict(altered[0]['visible_facts'],Approval='Pending' if altered[0]['visible_facts']['Approval']=='Approved' else 'Approved')
                else: altered[0]['html']+=' data-answer="yes"'
                with self.subTest(kind=kind),self.assertRaises(ValueError): validate_triplet(altered)

    def test_metrics_separate_failures(self):
        r=[{'control':'image','status':'ok','group':'a','variant':'base','parsed':True,'truth':False,'question_type':'completed'},
           {'control':'image','status':'parse_failure','group':'a','variant':'semantic'},
           {'control':'image','status':'infrastructure_failure','group':'a','variant':'nuisance'}]
        m=metrics(r)['image'];self.assertEqual(m['false_completion_count'],1);self.assertEqual(m['parse_failures'],1);self.assertEqual(m['infrastructure_failures'],1)

    def test_policy_mutation_rejected_by_independent_oracle(self):
        with TemporaryDirectory() as d:
            with patch('verigate.pipeline.answer', side_effect=lambda s,q: not answer(s,q)):
                with self.assertRaises(ValueError): generate(Path(d),count=2)

if __name__=='__main__': unittest.main()
