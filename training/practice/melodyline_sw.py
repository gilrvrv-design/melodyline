import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,os; sys.path[:0]=[SRC]
import melodyline.path as P; P.SWITCH=float(os.environ.get('SWITCH',0))
