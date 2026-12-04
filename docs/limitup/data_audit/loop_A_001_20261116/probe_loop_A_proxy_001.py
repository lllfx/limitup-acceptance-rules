"""Non-billable model lookup through the user-specified proxy; secret-safe logging."""
from pathlib import Path
import datetime,json,urllib.request,urllib.parse,urllib.error

p=Path('/tmp/recap_anthropic_credentials.json')
d=json.loads(p.read_text())
proxy=d.get('proxy')
assert proxy, 'Proxy address missing'
assert urllib.parse.urlsplit(d['base_url']).hostname=='api.anthropic.com'
assert urllib.parse.urlsplit(proxy).scheme in ('http','https'), 'HTTP CONNECT proxy required for urllib'
opener=urllib.request.build_opener(urllib.request.ProxyHandler({'https':proxy,'http':proxy}))
record={'at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'method':'GET','url':'https://api.anthropic.com/v1/models/claude-opus-5-5',
        'billable_generation':False,'credentials_logged':False,'proxy_enabled':True}
request=urllib.request.Request(record['url'],headers={'anthropic-version':'2023-06-01','x-api-key':d['api_key']})
try:
 with opener.open(request,timeout=30) as r:
  payload=json.loads(r.read())
  record.update(http_status=r.status,model={k:payload[k] for k in ['id','display_name','created_at','type'] if k in payload})
except urllib.error.HTTPError as error:
 record['http_status']=error.code
 try:record['api_error_type']=json.loads(error.read()).get('error',{}).get('type')
 except Exception:pass
except Exception as error:record['error_type']=type(error).__name__
out=Path('/workspace/public/paper3/limitup_pilot/loop_A_001_preflight/official_api_proxy_probe_001.json')
assert not out.exists()
out.write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
