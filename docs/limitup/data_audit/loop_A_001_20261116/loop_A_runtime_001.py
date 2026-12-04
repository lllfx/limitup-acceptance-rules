"""Timing/response instrumentation only; run unmodified frozen stage A code.

Credentials are read into memory from a private local JSON file. Never print or
serialize the key, the credentials document, or request headers.
"""
from pathlib import Path
import datetime,hashlib,json,os,runpy,sys,time,urllib.parse,urllib.request

REPO=Path('/tmp/recap_loop_A_3a0f00e')
BASE=Path('/workspace/public/paper3/limitup_pilot')
OUT=BASE/'loop_A_001'
AUDIT=BASE/'loop_A_001_preflight'
CREDS=Path('/tmp/recap_anthropic_credentials.json')
UTC=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()

def main():
    credentials=json.loads(CREDS.read_text())
    secret=credentials['api_key']
    endpoint=urllib.parse.urlsplit(credentials['base_url'])
    assert endpoint.scheme=='https' and endpoint.hostname=='api.anthropic.com' and endpoint.port in (None,443)
    proxy=credentials.get('proxy')
    assert proxy, 'Proxy address missing in credentials JSON'
    proxy_parts=urllib.parse.urlsplit(proxy)
    assert proxy_parts.scheme in ('http','https'), 'This urllib runner requires an HTTP CONNECT proxy'
    assert not OUT.exists(), 'Output directory must be new'
    assert CREDS.stat().st_mode&0o077==0, 'Credentials file must be private'
    probe=json.loads((AUDIT/'official_api_proxy_probe_001.json').read_text())
    assert probe.get('http_status')==200 and probe.get('model',{}).get('id')=='claude-opus-5-5'
    os.environ['ANTHROPIC_API_KEY']=secret
    os.environ.pop('ANTHROPIC_BASE_URL',None)
    urllib.request.install_opener(urllib.request.build_opener(urllib.request.ProxyHandler({'http':proxy,'https':proxy})))
    sys.path.insert(0,str(REPO/'experiments/limitup_loop'))
    import core
    import proposer
    assert proposer.API_URL=='https://api.anthropic.com/v1/messages'
    timing=(AUDIT/'runtime_timings.jsonl').open('x')
    def log(item):
        timing.write((json.dumps({'at_utc':UTC(),**item},ensure_ascii=False).replace(secret,'[REDACTED]'))+'\n')
        timing.flush()
    context={'loss_call':None};counts={'loss':0,'parallel':0,'api':0}
    original_losses=core.Bench.losses
    def losses(self,exprs,years,seeds=core.SEEDS):
        assert tuple(years)==(2023,), 'Stage A must not evaluate promotion years'
        counts['loss']+=1; call=counts['loss'];previous=context['loss_call'];context['loss_call']=call
        start=time.perf_counter()
        before=set(Path(self.cache).glob('*.npy'))
        log({'type':'losses_start','call':call,'years':list(years),'seeds':list(seeds),'expressions':list(exprs)})
        try:
            result=original_losses(self,exprs,years,seeds)
            return result
        finally:
            log({'type':'losses_end','call':call,'seconds':time.perf_counter()-start,
                 'new_cache_files':[p.name for p in sorted(set(Path(self.cache).glob('*.npy'))-before)]})
            context['loss_call']=previous
    core.Bench.losses=losses
    original_parallel=core.Parallel
    class TimedParallel(original_parallel):
        def __call__(self,iterable):
            start=time.perf_counter();counts['parallel']+=1;call=counts['parallel']
            log({'type':'parallel_start','call':call,'loss_call':context['loss_call']})
            try:return super().__call__(iterable)
            finally:log({'type':'parallel_end','call':call,'loss_call':context['loss_call'],'seconds':time.perf_counter()-start})
    core.Parallel=TimedParallel
    original_urlopen=urllib.request.urlopen
    class CapturedResponse:
        def __init__(self,response,number,start):self.response,self.number,self.start=response,number,start
        def __enter__(self):self.response.__enter__();return self
        def __exit__(self,*args):return self.response.__exit__(*args)
        def read(self,*args,**kwargs):
            data=self.response.read(*args,**kwargs)
            (AUDIT/f'api_response_{self.number:03d}.json').write_bytes(data.replace(secret.encode(),b'[REDACTED]'))
            payload=json.loads(data)
            log({'type':'api_response','call':self.number,'seconds':time.perf_counter()-self.start,
                 'request_id':self.response.headers.get('request-id'),
                 'response_id':payload.get('id'),'model':payload.get('model'),'usage':payload.get('usage'),
                 'stop_reason':payload.get('stop_reason')})
            return data
        def __getattr__(self,name):return getattr(self.response,name)
    def urlopen(request,*args,**kwargs):
        url=request.full_url if isinstance(request,urllib.request.Request) else str(request)
        if url!=proposer.API_URL:return original_urlopen(request,*args,**kwargs)
        counts['api']+=1;number=counts['api'];start=time.perf_counter()
        log({'type':'api_start','call':number,'url':url})
        try:return CapturedResponse(original_urlopen(request,*args,**kwargs),number,start)
        except Exception as error:
            log({'type':'api_error','call':number,'seconds':time.perf_counter()-start,'error_type':type(error).__name__,
                 'http_status':getattr(error,'code',None)})
            raise
    urllib.request.urlopen=urlopen
    sys.argv=[str(REPO/'experiments/limitup_loop/run_loop.py'),
              '--table',str(BASE/'events_frozen_001/events.parquet'),
              '--cache',str(BASE/'loop_cache'),'--out',str(OUT),'--root','R1','--proposer','llm',
              '--run-id','0','--rounds','3','--per-round','8','--no-promotion',
              '--model','claude-opus-5-5','--price-in','4','--price-out','20',
              '--budget','200','--budget-file',str(BASE/'loop_budget.json'),'--n-jobs','32']
    log({'type':'invocation','argv':sys.argv,'instrumentation':'Timers and response-only capture; original evaluation/proposer code unchanged.'})
    try:runpy.run_path(sys.argv[0],run_name='__main__')
    finally:timing.close()

if __name__=='__main__':main()
