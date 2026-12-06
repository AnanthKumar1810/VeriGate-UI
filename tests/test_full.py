import json, os, unittest,hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import run_full
from verigate.pipeline import generate

class FullRunTests(unittest.TestCase):
    def test_resume_skips_success_and_parse_failures(self):
        before=Path.cwd()
        with TemporaryDirectory() as d:
            try:
                os.chdir(d);folder=Path('dataset');generate(folder,count=2)
                rows=list(map(json.loads,(folder/'private.jsonl').read_text().splitlines()))
                for row in rows: (folder/row['image']).write_bytes(b'fixture image')
                (folder/'dom-text.json').write_text(json.dumps({r['id']:'Visible text' for r in rows}))
                Path('visual-layout-audit.json').write_text(json.dumps([{'id':r['id'],'status':'pass','image_sha256':hashlib.sha256(b'fixture image').hexdigest(),'facts':[{'label':k,'value':v} for k,v in r['visible_facts'].items()]} for r in rows]))
                with patch.object(run_full,'DATASETS',('dataset',)),patch.object(run_full,'call_gemini',return_value={'raw':'NO','parsed':False}) as caller:
                    run_full.run(0,1,18);self.assertEqual(caller.call_count,18)
                    caller.reset_mock();run_full.run(0,1,18);self.assertEqual(caller.call_count,0)
                    self.assertEqual(len(json.loads(Path('full-evaluation.json').read_text())['records']),18)
            finally:os.chdir(before)
