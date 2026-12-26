"""The final exam (final/final.py) with 'mix...' among the model names; its per-song log goes to moe/final.log, not final/final.log.
runf.py now ../sh/r14.npz mix:3      (run from anywhere; with no names it scores the highest-note baseline only)"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,os
D=WORK+'/'; sys.path[:0]=[D+'final',SRC,D+'m101',D+'moe']
src=open(CODE+'/exams/first/final.py').read().replace("HERE+'/final.log'","'"+D+"moe/final.log'"); head,main=src.split("if __name__=='__main__':"); os.chdir(D+'final')
exec(head); import moemix; _plain=use
def use(t): moemix.use(t) if t.startswith('mix') else _plain(t)
if __name__=='__main__': exec(main.replace('\n    ','\n'))
