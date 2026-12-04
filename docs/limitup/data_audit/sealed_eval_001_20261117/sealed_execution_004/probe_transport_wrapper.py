"""Transport-only evidence capture around the unchanged registered knowledge probe."""
import io
import json
import os
from pathlib import Path
import runpy
import sys
import urllib.parse
import urllib.request

creds = json.loads(Path('/tmp/recap_anthropic_credentials.json').read_text())
assert urllib.parse.urlparse(creds.get('base_url', 'https://api.anthropic.com')).hostname == 'api.anthropic.com'
os.environ['ANTHROPIC_API_KEY'] = creds['api_key']
if creds.get('proxy'):
    os.environ['HTTPS_PROXY'] = creds['proxy']
    os.environ['HTTP_PROXY'] = creds['proxy']
    urllib.request.install_opener(urllib.request.build_opener(urllib.request.ProxyHandler(
        {'https': creds['proxy'], 'http': creds['proxy']})))

out = Path('/workspace/public/paper3/limitup_pilot/sealed_eval_001/probe_transport')
out.mkdir(exist_ok=False)
original = urllib.request.urlopen
calls = []

def captured_urlopen(req, *args, **kwargs):
    assert req.full_url == 'https://api.anthropic.com/v1/messages'
    i = len(calls) + 1
    body = json.loads(req.data)
    assert body['model'] == 'claude-opus-5-5'
    # The API key is in the request headers, which are never saved.
    assert creds['api_key'] not in req.data.decode()
    (out / f'{i:02d}_request.json').write_text(json.dumps(body, indent=2) + '\n')
    with original(req, *args, **kwargs) as response:
        raw = response.read()
    assert creds['api_key'].encode() not in raw
    (out / f'{i:02d}_response.json').write_bytes(raw)
    reply = json.loads(raw)
    calls.append({'call': i, 'requested_model': body['model'], 'returned_model': reply.get('model'),
                  'usage': reply.get('usage'), 'endpoint_is_official': True})
    (out / 'calls.json').write_text(json.dumps(calls, indent=2) + '\n')
    return io.BytesIO(raw)

urllib.request.urlopen = captured_urlopen
script = Path('/tmp/recap_sealed_8c03b01/experiments/limitup_loop/knowledge_probe.py')
sys.path.insert(0, str(script.parent))
sys.argv = [str(script)] + sys.argv[1:]
runpy.run_path(str(script), run_name='__main__')
