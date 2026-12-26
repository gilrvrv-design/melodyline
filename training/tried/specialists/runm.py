"""Runs sh/hubblend.py or sh/fresh.py with 'mix...' among the model names:  runm.py hubblend.py now ../sh/r14.npz mix"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,os,runpy
S=WORK+'/'; os.chdir(S+'sh'); sys.path[:0]=[S+'sh',S+'final',SRC,S+'m101',S+'moe']
import final as X, moemix
_plain=X.use; X.use=lambda t:moemix.use(t) if t.startswith('mix') else _plain(t)
sys.argv=sys.argv[1:]; runpy.run_path(os.path.join(CODE,'practice',os.path.basename(sys.argv[0])),run_name='__main__')
