import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from verigate.evaluate import APIError, evaluate, metrics
from verigate.pipeline import generate


class EvaluationTests(unittest.TestCase):
    def dataset(self, path):
        generate(path,count=2)
        rows=[json.loads(x) for x in (path/'private.jsonl').read_text().splitlines()]
        (path/'dom-text.json').write_text(json.dumps({r['id']:'Actual browser text' for r in rows}))

    def test_auth_failure_stops_and_is_saved(self):
        with TemporaryDirectory() as d:
            path=Path(d);self.dataset(path)
            with patch('verigate.evaluate.call_openai',side_effect=APIError(401,'expired_secret_key')) as call:
                report=evaluate(path,'test',3)
            self.assertEqual(call.call_count,1)
            self.assertIn('expired_secret_key',report['stopped_reason'])
            self.assertEqual(json.loads((path/'evaluation.json').read_text())['live_api_calls_attempted'],1)

    def test_controls_send_browser_text_without_private_truth(self):
        with TemporaryDirectory() as d:
            path=Path(d);self.dataset(path)
            with patch('verigate.evaluate.call_openai',return_value={'raw':'YES','parsed':True}) as call:
                report=evaluate(path,'test',3)
            self.assertEqual(call.call_count,9)
            image,question,dom=call.call_args_list[:3]
            self.assertIsNotNone(image.args[1]);self.assertIsNone(question.args[1]);self.assertIsNone(dom.args[1])
            self.assertIn('Actual browser text',dom.args[0]);self.assertNotIn('Actual browser text',question.args[0])
            self.assertEqual(report['metrics']['image']['complete_triplets'],1)

    def test_flip_is_not_correctness(self):
        records=[dict(control='image',status='ok',group='x',variant=v,parsed=p,truth=t,question_type='eligible')
                 for v,p,t in [('base',True,False),('semantic',False,True),('nuisance',True,False)]]
        m=metrics(records)['image']
        self.assertEqual(m['semantic_flip_rate'],1)
        self.assertEqual(m['triplet_all_correct_rate'],0)

    def test_exact_paired_test_and_failure_denominators(self):
        records=[]
        for i in range(4):
            base_correct=i<3
            for variant,truth,prediction in [('base',False,not base_correct),('semantic',True,not base_correct),('nuisance',False,not base_correct)]:
                records.append(dict(control='image',status='ok',group=str(i),variant=variant,parsed=prediction,truth=truth,question_type='completed'))
        result=metrics(records)['image']
        self.assertEqual(result['mcnemar_exact_p'],0.625)
        self.assertEqual(result['counterfactual_pair_accuracy'],0)
        self.assertEqual(result['incomplete_parsed_denominator'],8)
        self.assertEqual(result['false_completion_count'],2)
