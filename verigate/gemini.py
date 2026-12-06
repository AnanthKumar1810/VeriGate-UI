import base64, json, os, subprocess
from pathlib import Path
from .evaluate import APIError, parse_yes_no


def call_gemini(question, image, model):
    if not os.environ.get('GEMINI_API_KEY'): raise RuntimeError('GEMINI_API_KEY unavailable')
    parts=[{'text':'Answer only YES or NO. '+question}]
    if image:
        parts.append({'inlineData':{'mimeType':'image/png','data':base64.b64encode(image.read_bytes()).decode()}})
    payload={'contents':[{'role':'user','parts':parts}],
             'generationConfig':{'temperature':0,'maxOutputTokens':256}}
    if model.startswith('gemini-2.5-'):
        payload['generationConfig']['thinkingConfig']={'thinkingBudget':0}
    process=subprocess.run(['node',str(Path(__file__).resolve().parent.parent/'gemini-transport.js')],
        input=json.dumps({'model':model,'payload':payload}),text=True,capture_output=True,timeout=55)
    if process.returncode: raise APIError(0,'transport_process_failure')
    envelope=json.loads(process.stdout)
    if envelope['status']!=200:
        raise APIError(envelope['status'],envelope.get('body',{}).get('error',{}).get('status') or envelope.get('code','transport_failure'))
    result=envelope['body']; candidates=result.get('candidates',[])
    text=''.join(p.get('text','') for c in candidates for p in c.get('content',{}).get('parts',[]) if not p.get('thought'))
    return {'raw':text,'parsed':parse_yes_no(text),'response_id':result.get('responseId'),
            'usage':result.get('usageMetadata'),'response_model':result.get('modelVersion'),
            'finish_reason':candidates[0].get('finishReason') if candidates else None}
