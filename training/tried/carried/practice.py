"""The practice sets with melodyline itself, the trees of 1.3.0 beside another file of trees: practice.py exam.pkl r17.npz out.pkl
exam.pkl: [(file, song id, kind, notes, y, bar)] of the practice sets; at most 120 versions a kind, the same ones for both."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import pickle,collections,numpy as np
from multiprocessing import Pool
import final as X
import melodyline.finder as F
TS=['now',sys.argv[2]]
def f1(N,y,got):
    K=lambda i:{(round(N[k,0]*8),int(N[k,2])%12) for k in i if y[k]>=0}; A=K(np.where(y==1)[0]); G=K(got); return 2*len(A&G)/max(1,len(A)+len(G))
def one(d):
    f,sid,kind,N,y,b=d; N=N.astype(float); y=np.asarray(y).astype(int); u,p=np.unique(N[:,4],return_inverse=True); ix=[np.where(p==k)[0] for k in range(len(u))]
    players=[[(N[j,0],N[j,1],int(N[j,2]),int(N[j,3])) for j in q] for q in ix]; out=[]
    for t in TS: X.use(t); out.append(f1(N,y,[ix[a][i] for a,i in F.find_melody(players,(int(round(b or 4)),4))]))
    return kind.split(':')[0],sid,out
if __name__=='__main__':
    D=pickle.load(open(sys.argv[1],'rb')); r=np.random.default_rng(0); by=collections.defaultdict(list)
    for d in D: by[d[2].split(':')[0]].append(d)
    J=[k[i] for k in by.values() for i in sorted(r.permutation(len(k))[:120])]
    with Pool(3) as p: R=p.map(one,J,chunksize=2)
    pickle.dump(R,open(sys.argv[3],'wb')); G=collections.defaultdict(list)
    for k,s,o in R: G[k].append(o)
    G['all']=[o for k,s,o in R]
    for k,v in G.items():
        v=np.array(v); d=v[:,1]-v[:,0]; bs=np.random.default_rng(0).choice(d,(4000,len(d))).mean(1)
        print(f'{k:6}{len(v):5}  1.3.0 {100*v[:,0].mean():5.1f}  new {100*v[:,1].mean():5.1f}  change {100*d.mean():+5.2f} ({100*np.percentile(bs,2.5):+.2f} to {100*np.percentile(bs,97.5):+.2f})  better {(d>.005).sum()} worse {(d<-.005).sum()}')
