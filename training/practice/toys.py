"""melodyline's short checks for models and blends as final.py names them: how many of each pass."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import os,melodyline_sw
import sys,numpy as np; S=WORK; sys.path[:0]=[S+'/final',SRC,S+'/m101']
import final as X; F=X.F
TW=[60,60,67,67,69,69,67,65,65,64,64,62,62,60,60,60]*2; BASS=[48,52,53,52,50,48,47,48]*2
def notes(p,l=1.0,s=0.0): return [(s+i*l,l*0.9,x,80) for i,x in enumerate(p)]
def P(pl): return [pl[p][i][2] for p,i in F.find_melody(pl,(4,4))]
a=[45,52,47,50]
def checks():
    yield P([notes(a)+notes(BASS[:4],2.0,4.0)+notes(a,s=12.0)+notes(BASS[:4],2.0,16.0), notes(TW[:8],s=4.0)+notes(TW[:8],s=16.0)])==a+TW[:8]+a+TW[:8]
    yield P([notes(TW[:8])+notes(TW[8:12],s=9.0),[*notes(BASS[:4],2.0),(8.0,0.9,40,80)]])==TW[:12]
    yield P([notes(TW[:8],s=4.0),[(0.0,4.0,36,80),*notes(BASS[:4],2.0,4.0)]])==TW[:8]
    yield [p for p in P([notes(TW[:8])+notes(TW[8:16],s=12.0), notes(BASS[:4],2.0)+[(8.0,2.0,55,80),(10.0,2.0,57,80)]+notes(BASS[4:8],2.0,12.0)]) if p<60]==[55,57]
    yield P([notes(TW),notes(BASS,2.0)])==TW
    yield P([notes(BASS,2.0),notes(TW)])==TW
for t in sys.argv[1:]: X.use(t); print(t,[int(c) for c in checks()])
