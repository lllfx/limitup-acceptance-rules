"""Capture API bodies without headers; enforce interface checks without editing proposals/prompts."""
import datetime,json,os,sys,time,urllib.request
from pathlib import Path

def install():
    import proposer
    secret=os.environ.get('ANTHROPIC_API_KEY')
    if not secret:raise RuntimeError('ANTHROPIC_API_KEY must be inherited from the environment')
    root=Path(os.environ['RECAP_GENERALIZATION_OUT']).resolve()
    run=Path(sys.argv[sys.argv.index('--out')+1]).resolve()
    if run.parent.parent!=root or run.parent.name=='hold_lgbm':raise RuntimeError('Invalid or voided run directory')
    folder=root/'api_audit'/run.parent.name/run.name
    folder.mkdir(parents=True,exist_ok=True)
    def save(name,obj):
        data=(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode().replace(secret.encode(),b'[REDACTED]')
        (folder/name).write_bytes(data)
    def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
    original=urllib.request.urlopen
    count=0
    class Captured:
        def __init__(self,response,n,start):self.response,self.n,self.start=response,n,start
        def __enter__(self):self.response.__enter__();return self
        def __exit__(self,*args):return self.response.__exit__(*args)
        def __getattr__(self,name):return getattr(self.response,name)
        def read(self,*args,**kwargs):
            data=self.response.read(*args,**kwargs)
            (folder/('response_%03d.json'%self.n)).write_bytes(data.replace(secret.encode(),b'[REDACTED]'))
            obj=json.loads(data)
            save('response_%03d_meta.json'%self.n,dict(at_utc=now(),seconds=time.monotonic()-self.start,model=obj.get('model'),usage=obj.get('usage'),stop_reason=obj.get('stop_reason'),request_id=self.response.headers.get('request-id')))
            return data
    def urlopen(req,*args,**kwargs):
        nonlocal count
        url=req.full_url if isinstance(req,urllib.request.Request) else str(req)
        if url!='https://api.anthropic.com/v1/messages':raise RuntimeError('Only the registered official API endpoint is allowed')
        count+=1
        body=json.loads(req.data)
        if body['model']!='claude-opus-5-5':raise RuntimeError('Request model differs from registration')
        (folder/('request_%03d.json'%count)).write_bytes(req.data.replace(secret.encode(),b'[REDACTED]'))
        start=time.monotonic()
        try:return Captured(original(req,*args,**kwargs),count,start)
        except BaseException as exc:
            save('error_%03d.json'%count,dict(at_utc=now(),error_type=type(exc).__name__,http_status=getattr(exc,'code',None)))
            raise
    urllib.request.urlopen=urlopen
    original_propose=proposer.LLM.propose
    def propose(self,*args,**kwargs):
        try:result=original_propose(self,*args,**kwargs)
        except BaseException as exc:
            save('interface_error_%03d.json'%count,dict(at_utc=now(),error_type=type(exc).__name__,automatic_retry=False))
            raise
        proposals,meta,raw=result
        problems=[]
        if meta.get('model')!=self.model:problems.append('response model mismatch')
        if meta.get('parse_error'):problems.append('proposal parse error')
        if not proposals:problems.append('no parsed proposals')
        save('interface_%03d.json'%count,dict(at_utc=now(),passed=not problems,model=meta.get('model'),returned=len(proposals),problems=problems,check='interface only; proposal validity and gains not inspected'))
        if problems:raise SystemExit('Interface gate failed; queue must stop without retry: '+', '.join(problems))
        return result
    proposer.LLM.propose=propose
