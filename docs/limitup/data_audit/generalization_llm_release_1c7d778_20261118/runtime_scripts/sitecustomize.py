"""Execution-only official API transport and interface guard; never loads credential files."""
import os,sys
if os.environ.get('RECAP_LLM_INTERFACE_GUARD')=='1' and '--proposer' in sys.argv and sys.argv[sys.argv.index('--proposer')+1]=='llm':
    from llm_transport import install
    install()
