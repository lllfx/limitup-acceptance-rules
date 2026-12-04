"""Execution transport only: official proxy, request capture and first-round gate.

No model, feature, prompt, parser, statistic or budget implementation is changed.
No request headers or credentials are recorded.
"""
import datetime as _dt
import json as _json
import os as _os
from pathlib import Path as _Path
import sys as _sys
import time as _time
import urllib.parse as _parse
import urllib.request as _request

_root=_Path(_os.environ['RECAP_GENERALIZATION_OUT'])
_credentials_path=_Path('/tmp/recap_anthropic_credentials.json')
assert _credentials_path.stat().st_mode&0o077==0
_credentials=_json.loads(_credentials_path.read_text())
_endpoint=_parse.urlsplit(_credentials['base_url'])
assert _endpoint.scheme=='https' and _endpoint.hostname=='api.anthropic.com' and _endpoint.port in (None,443)
_secret=_credentials['api_key']
_proxy=_credentials['proxy']
assert _parse.urlsplit(_proxy).scheme in ('http','https')
_os.environ['ANTHROPIC_API_KEY']=_secret
_os.environ.pop('ANTHROPIC_BASE_URL',None)
_request.install_opener(_request.build_opener(_request.ProxyHandler({'http':_proxy,'https':_proxy})))
_original=_request.urlopen
_count=0


def _utc():return _dt.datetime.now(_dt.timezone.utc).isoformat()


def _private_safe_bytes(data):return data.replace(_secret.encode(),b'[REDACTED]')


def _save(path,obj):
    path.write_bytes(_private_safe_bytes((_json.dumps(obj,indent=2)+'\n').encode()))


class _Captured:
    def __init__(self,response,folder,number,start):self.response,self.folder,self.number,self.start=response,folder,number,start
    def __enter__(self):self.response.__enter__();return self
    def __exit__(self,*args):return self.response.__exit__(*args)
    def __getattr__(self,name):return getattr(self.response,name)
    def read(self,*args,**kwargs):
        data=self.response.read(*args,**kwargs)
        (self.folder/('response_%03d.json'%self.number)).write_bytes(_private_safe_bytes(data))
        obj=_json.loads(data)
        _save(self.folder/('response_%03d_meta.json'%self.number),dict(at_utc=_utc(),seconds=_time.monotonic()-self.start,
              model=obj.get('model'),usage=obj.get('usage'),stop_reason=obj.get('stop_reason'),
              request_id=self.response.headers.get('request-id')))
        return data


def _urlopen(req,*args,**kwargs):
    global _count
    url=req.full_url if isinstance(req,_request.Request) else str(req)
    if url!='https://api.anthropic.com/v1/messages':
        return _original(req,*args,**kwargs)
    argv=_sys.argv
    assert '--out' in argv and '--proposer' in argv and argv[argv.index('--proposer')+1]=='llm'
    dest=_Path(argv[argv.index('--out')+1]).resolve()
    assert dest.parent.parent==_root
    _count+=1
    folder=_root/'api_audit'/dest.parent.name/dest.name
    folder.mkdir(parents=True,exist_ok=True)
    gatepath=_root/'first_round_gate.json'
    while True:
        gate=_json.loads(gatepath.read_text())
        first=dest==_Path(gate['first_run']) and _count==1
        if gate['status']=='passed' or (gate['status']=='pending' and first):break
        if gate['status']!='pending':raise RuntimeError('First-round quality gate failed; no further API call permitted')
        _time.sleep(.2)
    body=_json.loads(req.data)
    assert body['model']=='claude-opus-5-5'
    (folder/('request_%03d.json'%_count)).write_bytes(_private_safe_bytes(req.data))
    start=_time.monotonic()
    try:
        response=_original(req,*args,**kwargs)
        return _Captured(response,folder,_count,start)
    except BaseException as exc:
        _save(folder/('error_%03d.json'%_count),dict(at_utc=_utc(),error_type=type(exc).__name__,http_status=getattr(exc,'code',None)))
        raise

_request.urlopen=_urlopen
