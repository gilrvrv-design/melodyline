"""The final exam (final/final.py) with the judge's names among the models; its per-song log goes to judge/final.log, not final/final.log.
runf.py now ../sh/r14.npz paper:$MELODYLINE_WORK/sh/r14.npz judge spans     (with no names it scores the highest-note baseline only)"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,os
D=WORK+'/'; sys.path[:0]=[D+'final',SRC,D+'m101',D+'sh',D+'judge']
src=open(CODE+'/exams/first/final.py').read().replace("HERE+'/final.log'","'"+D+"judge/final.log'"); head,main=src.split("if __name__=='__main__':"); os.chdir(D+'final')
exec(head); import jm
class _X: pass
_X.F=F; _X.use=staticmethod(use); jm.wrap(_X); use=_X.use
if __name__=='__main__': exec(main.replace('\n    ','\n'))
