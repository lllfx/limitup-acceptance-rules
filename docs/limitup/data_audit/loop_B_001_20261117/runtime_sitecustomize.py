"""Runtime-only audit; frozen evaluation and proposal functions remain unchanged."""
import atexit,datetime,json,os,sys,time,urllib.request
from pathlib import Path
if Path(sys.argv[0]).name=='run_loop.py' and '--out' in sys.argv:
 out=Path(sys.argv[sys.argv.index('--out')+1]); audit=Path(os.environ['RECAP_STAGE_B_AUDIT'])/out.name
 audit.mkdir(exist_ok=False,parents=True)
 secret=os.environ.get('ANTHROPIC_API_KEY','')
 def write(name,data):
  text=json.dumps(data,ensure_ascii=False,indent=2)
  if secret:text=text.replace(secret,'[REDACTED]')
  (audit/name).write_text(text+'\n')
 counter={'api':0,'loss':0,'parallel':0}
 fh=(audit/'runtime_timings.jsonl').open('x')
 def log(rec):
  s=json.dumps({'at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),**rec},ensure_ascii=False)
  if secret:s=s.replace(secret,'[REDACTED]')
  fh.write(s+'\n');fh.flush()
 original=urllib.request.urlopen
 class Response:
  def __init__(self,r,k,t):self.r,self.k,self.t=r,k,t
  def __enter__(self):self.r.__enter__();return self
  def __exit__(self,*a):return self.r.__exit__(*a)
  def __getattr__(self,n):return getattr(self.r,n)
  def read(self,*a,**kw):
   data=self.r.read(*a,**kw);payload=json.loads(data)
   write('api_response_%03d.json'%self.k,payload)
   log({'type':'api_response','call':self.k,'seconds':time.perf_counter()-self.t,'request_id':self.r.headers.get('request-id'),'model':payload.get('model'),'usage':payload.get('usage'),'stop_reason':payload.get('stop_reason')})
   return data
 def urlopen(req,*a,**kw):
  url=req.full_url if isinstance(req,urllib.request.Request) else str(req)
  if url!='https://api.anthropic.com/v1/messages':return original(req,*a,**kw)
  payload=json.loads(req.data); assert payload['model']=='claude-opus-5-5'
  b=Path(os.environ['RECAP_STAGE_B_BUDGET']); spent=json.loads(b.read_text())['usd'] if b.exists() else 0
  prior=float(os.environ['RECAP_STAGE_A_USD'])
  upper=((len(payload.get('system',''))+len(payload['messages'][0]['content']))//2*4+payload['max_tokens']*20)/1e6
  if prior+spent+upper>200:raise SystemExit('Combined stage A+B budget cap reached')
  counter['api']+=1;k=counter['api'];t=time.perf_counter();write('api_request_body_%03d.json'%k,payload)
  log({'type':'api_start','call':k,'url':url})
  try:return Response(original(req,*a,**kw),k,t)
  except Exception as e:
   log({'type':'api_error','call':k,'error_type':type(e).__name__,'http_status':getattr(e,'code',None)});raise
 urllib.request.urlopen=urlopen
 sys.path.insert(0,os.environ['RECAP_STAGE_B_SOURCE'])
 import core
 real_losses=core.Bench.losses
 def losses(self,exprs,years,seeds=core.SEEDS):
  counter['loss']+=1;k=counter['loss'];t=time.perf_counter()
  assert set(years)<=set((2023,2024,2025))
  log({'type':'losses_start','call':k,'years':list(years),'seeds':list(seeds),'expressions':list(exprs)})
  try:return real_losses(self,exprs,years,seeds)
  finally:log({'type':'losses_end','call':k,'seconds':time.perf_counter()-t})
 core.Bench.losses=losses
 real_parallel=core.Parallel
 class TimedParallel(real_parallel):
  def __call__(self,it):
   counter['parallel']+=1;k=counter['parallel'];t=time.perf_counter()
   log({'type':'fit_group_start','call':k})
   try:return super().__call__(it)
   finally:log({'type':'fit_group_end','call':k,'seconds':time.perf_counter()-t})
 core.Parallel=TimedParallel
 log({'type':'invocation','argv':sys.argv,'evaluation_code_unchanged':True})
 atexit.register(fh.close)
