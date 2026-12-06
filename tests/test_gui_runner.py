import hashlib,json,os,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from verigate.gui import generate
from run_gui import run

class GUIRunnerTests(unittest.TestCase):
    def test_resume_and_changed_input_guard(self):
        previous=Path.cwd()
        with TemporaryDirectory() as d:
            try:
                os.chdir(d);generate();p=Path('gui-dataset')
                rows=list(map(json.loads,(p/'private.jsonl').read_text().splitlines()));audits=[]
                for r in rows:
                    (p/r['image']).write_bytes(b'unit fixture')
                    target=next(x for x in r['state']['rows'] if x['id']==r['state']['target'])
                    facts={'target':r['state']['target'],'rows':[{'id':target['id'],'approval':'Approved' if target['approval'] else 'Pending','security':'Passed' if target['security'] else 'Failed'}],
                           'marked_id':r['state']['selected_id'],'blocking_dialog':r['state']['modal'],'primary_hit':not r['state']['modal'],'disabled':False}
                    audits.append(dict(id=r['id'],status='pass',facts=facts,image_sha256=hashlib.sha256(b'unit fixture').hexdigest()))
                (p/'audit.json').write_text(json.dumps(audits));(p/'dom-text.json').write_text(json.dumps({r['id']:'visible fixture' for r in rows}))
                with patch('run_gui.call_gemini',return_value={'raw':'NO','parsed':False}) as caller:
                    run(54,0);self.assertEqual(caller.call_count,54)
                    caller.reset_mock();run(54,0);self.assertEqual(caller.call_count,0)
                    (p/rows[0]['image']).write_bytes(b'changed')
                    with self.assertRaises(ValueError):run(54,0)
                    self.assertEqual(caller.call_count,0)
            finally:os.chdir(previous)
