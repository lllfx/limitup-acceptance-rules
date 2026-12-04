"""Synthetic interface guard test. Never calls an API or reads real credentials."""
import os,sys,tempfile
from pathlib import Path
import proposer,llm_transport

def main():
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);run=root/'hold_logit'/'loop_R1_llm_0';run.mkdir(parents=True)
        os.environ['ANTHROPIC_API_KEY']='synthetic-test-key'
        os.environ['RECAP_GENERALIZATION_OUT']=str(root)
        sys.argv=['run_loop.py','--proposer','llm','--out',str(run)]
        mode=['valid'];calls=[]
        def stub(self,*args,**kwargs):
            calls.append(mode[0])
            return ([{'name':'constant','features':[{'expr':'0'}]}] if mode[0]!='empty' else [],
                    {'model':'wrong' if mode[0]=='mismatch' else 'claude-opus-5-5',
                     **({'parse_error':'bad JSON'} if mode[0]=='parse' else {})},'')
        proposer.LLM.propose=stub;llm_transport.install()
        obj=object.__new__(proposer.LLM);obj.model='claude-opus-5-5'
        assert len(obj.propose(None,[],[],8)[0])==1
        for value in ['mismatch','parse','empty']:
            mode[0]=value
            try:obj.propose(None,[],[],8)
            except SystemExit:pass
            else:raise AssertionError(value)
        assert calls==['valid','mismatch','parse','empty']
        print('PASS: invalid expression allowed; model mismatch, parse failure and empty proposals stop; no retries or real API calls.')
if __name__=='__main__':main()
