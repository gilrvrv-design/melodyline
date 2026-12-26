"""Runs sh/hubblend.py, sh/fresh.py or sh/toys.py with the judge's names among the models:  runj.py hubblend.py now r14.npz paper:r14.npz judge spans"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,os,runpy
S=WORK+'/'; os.chdir(S+'sh'); sys.path[:0]=[S+'sh',S+'judge']
import jm,final as X; X.F=jm.F; jm.wrap(X)
sys.argv=sys.argv[1:]; runpy.run_path(os.path.join(CODE,'practice',os.path.basename(sys.argv[0])),run_name='__main__')
