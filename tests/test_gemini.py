import json, os, unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from verigate.gemini import call_gemini
from verigate.evaluate import APIError

class GeminiTests(unittest.TestCase):
    def test_image_payload_and_response(self):
        response={'status':200,'body':{'candidates':[{'content':{'parts':[{'text':'YES'}]},'finishReason':'STOP'}],'modelVersion':'test'}}
        with TemporaryDirectory() as d:
            image=Path(d)/'image.png';image.write_bytes(b'fixture')
            with patch.dict(os.environ,{'GEMINI_API_KEY':'test'}),patch('verigate.gemini.subprocess.run',return_value=SimpleNamespace(returncode=0,stdout=json.dumps(response))) as run:
                result=call_gemini('question',image,'gemini-2.5-flash-lite')
                payload=json.loads(run.call_args.kwargs['input'])
                self.assertEqual(payload['payload']['contents'][0]['parts'][1]['inlineData']['mimeType'],'image/png')
                self.assertTrue(result['parsed'])
                self.assertNotIn('test',run.call_args.args[0])

    def test_quota_error_sanitized(self):
        response={'status':429,'body':{'error':{'status':'RESOURCE_EXHAUSTED','message':'secret should never be stored'}}}
        with patch.dict(os.environ,{'GEMINI_API_KEY':'test'}),patch('verigate.gemini.subprocess.run',return_value=SimpleNamespace(returncode=0,stdout=json.dumps(response))):
            with self.assertRaises(APIError) as error: call_gemini('question',None,'gemini-2.5-flash-lite')
            self.assertEqual(error.exception.status,429)
            self.assertNotIn('secret',str(error.exception))
