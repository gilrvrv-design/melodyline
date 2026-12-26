"""Karaoke songs where another part, no copy of the singer's, moves with the singer nearly as well: which of the two is the melody is then a guess."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import pickle,numpy as np,collections
R=[r for f in('nine.pkl','big.pkl','big2.pkl') for r in pickle.load(open(f,'rb'))]; out=[]
for n,(ch,same,sig,f) in R:
    a=np.unique([round(x[0]*8) for x in ch[same[0]]]); hi=np.mean([x[2] for x in ch[same[0]]]); w=[]
    for k,v in ch.items():
        if k in same: continue
        b=np.unique([round(x[0]*8) for x in v]); near=lambda p,q:np.mean(np.isin(p,q)|np.isin(p-1,q)|np.isin(p+1,q)); s=min(near(a,b),near(b,a))
        if s>.85: w.append((round(float(s),2),round(float(np.mean([x[2] for x in v])-hi),1)))
    if w: out.append((n[:60],w))
print(len(R),'songs; with such a part',len(out),'; where it is the higher one',sum(any(d>0 for _,d in w) for _,w in out)); [print(x) for x in out[:8]]
