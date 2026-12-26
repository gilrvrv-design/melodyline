import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,numpy as np; sys.path[:0]=[SRC]
from melodyline.notes import Notes; from melodyline.clues import note_clues; from melodyline.trees import Trees; from melodyline.finder import MISSING
TW=[60,60,67,67,69,69,67,65,65,64,64,62,62,60,60,60]*2; BASS=[48,52,53,52,50,48,47,48]*2
def notes(p,l=1.0,s=0.0): return [(s+i*l,l*0.9,x,80) for i,x in enumerate(p)]
A=Notes.of([notes(TW[:8],s=4.0),[(0.0,4.0,36,80),*notes(BASS[:4],2.0,4.0)]],(4,4)); B=Notes.of([notes(TW[:8],s=4.0),notes(BASS[:4],2.0,4.0)],(4,4))
XA=np.nan_to_num(note_clues(A),nan=MISSING)[1:]; XB=np.nan_to_num(note_clues(B),nan=MISSING); lo=A.pitch[1:]<60
t=Trees.kept(np.load(sys.argv[1]),'first'); base=t.chance(XA); print('with held: low',base[lo].mean().round(3),'high',base[~lo].mean().round(3)); d=[]
for c in range(XA.shape[1]):
    if np.allclose(XA[:,c],XB[:,c]): continue
    X=XA.copy(); X[:,c]=XB[:,c]; p=t.chance(X); d.append((p[lo].mean()-base[lo].mean(),p[~lo].mean()-base[~lo].mean(),c,XA[lo,c][:2].round(2).tolist(),XB[lo,c][:2].round(2).tolist()))
print(len(d),'clues differ'); [print(x) for x in sorted(d)[:12]]
