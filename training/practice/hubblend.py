"""The Hub duets through melodyline, for models and blends as final.py names them."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import os,melodyline_sw
import sys,numpy as np; S=WORK; sys.path[:0]=[S+'/final',SRC,S+'/m101']
import final as X; F=X.F
D=np.load(S+'/sh/hub.npz',allow_pickle=True)['d'].tolist(); R=[]
def run(t,N,y,b):
    X.use(t); cs=np.unique(N[:,4]); ix=[np.where(N[:,4]==c)[0] for c in cs]
    got=[ix[p][i] for p,i in F.find_melody([[(N[j,0],N[j,1],int(N[j,2]),int(N[j,3])) for j in q] for q in ix],(int(b),4))]
    K=lambda i:{(round(N[k,0]*8),int(N[k,2])%12) for k in i}; A,B=K(np.where(y)[0]),K(got); return 2*len(A&B)/(len(A)+len(B))
for nm,N,y,b in D: r=[run(t,N,y,b) for t in sys.argv[1:]]; R.append(r); print(f"{nm:24}"+' '.join(f"{x:6.1%}" for x in r))
print('mean',[f"{np.mean(c):.1%}" for c in zip(*R)])
