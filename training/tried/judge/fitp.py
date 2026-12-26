"""A judge of two lines at a time, learned from the lessons (t_*.pkl): where two lines differ in a window, which is the more right there, and by how much.
fitp.py [check]  ->  judgep.pkl ; with 'check' two judges, each from half the songs, choose on the other half."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,os,pickle,time,collections,itertools,numpy as np
import warnings; warnings.filterwarnings('ignore')
from sklearn.ensemble import HistGradientBoostingRegressor as HG
from fitj import lessons,fold,sc,MODS,HERE
import lines
lines.seen(lines.Piece(np.array([[0,1,60,80,0],[1,1,62,80,0],[2,1,64,80,1.]]),4.),[0,1])
LOCAL=np.array([not n.startswith(('all_','vs_','before','after')) for n in lines.NAMES])
LEARN=list(itertools.combinations(['now','r14','paper','now1','r1','mix0','mix1'],2))+[('r14','hurt0'),('paper','hurt1'),('now','hurt0'),('now','high'),('r14','high'),('now','true'),('r14','true'),('paper','true')]
def differ(a,b): return (np.abs(np.nan_to_num(a[:,LOCAL],nan=-7)-np.nan_to_num(b[:,LOCAL],nan=-7))>1e-6).any(1)
def versus(a,b,c):
    """Two lines' windows side by side; ``c`` is the notes they share in each."""
    return np.hstack([a,b,a-b,(c/np.maximum(a[:,0],1))[:,None],(c/np.maximum(b[:,0],1))[:,None]])
def shared(C,w,nw,a,b): return np.bincount(w[np.intersect1d(C[a],C[b])],minlength=nw).astype(np.float32)
def pairs(t):
    """A song's lessons as pairs of lines in the windows where they differ: what is seen, and how much more right the first is."""
    K,F,R,C,w=t[2],t[3],t[4],t[6],t[7]; X=[];Y=[]; f=lambda r:2*r[:,0]/np.maximum(r[:,1]+r[:,2],1)
    for a,b in LEARN:
        if not ((K==a).any() and (K==b).any()): continue
        A,B,ra,rb=F[K==a],F[K==b],R[K==a],R[K==b]; k=differ(A,B)&(ra[:,1]>0); c=shared(C,w,len(A),a,b)
        if k.any(): d=f(ra[k])-f(rb[k]); X+=[versus(A[k],B[k],c[k]),versus(B[k],A[k],c[k])]; Y+=[d,-d]
    return (np.vstack(X),np.concatenate(Y)) if X else (np.zeros((0,3*len(LOCAL)+2),np.float32),np.zeros(0))
def trees(T,seed=0):
    Z=[pairs(t) for t in T]; X=np.vstack([z[0] for z in Z]); Y=np.concatenate([z[1] for z in Z]); print(X.shape,'pairs',flush=True)
    return HG(max_iter=400,learning_rate=.06,max_leaf_nodes=31,min_samples_leaf=100,l2_regularization=5,max_features=.5,random_state=seed,early_stopping=False).fit(X,Y)
def favour(J,F,C,w):
    """For lines' windows F (name -> rows): each line's lead over the others in every window, 0 where none differs."""
    ks=list(F); D={k:np.zeros(len(F[k])) for k in ks}
    for a,b in itertools.combinations(ks,2):
        k=differ(F[a],F[b]); c=shared(C,w,len(k),a,b)
        if k.any(): d=(J.predict(versus(F[a][k],F[b][k],c[k]))-J.predict(versus(F[b][k],F[a][k],c[k])))/2; D[a][k]+=d; D[b][k]-=d
    return D
def choose(t,J,margin=0.,base='paper',mods=MODS):
    K,F,R=t[2],t[3],t[4]; D=favour(J,{m:F[K==m] for m in mods},t[6],t[7]); T={m:R[K==m] for m in mods}; S={m:D[m].sum() for m in mods}
    best=max(mods,key=S.get); pick=best if S[best]>S[base]+margin*len(D[base]) else base
    A=np.array([D[m] for m in mods]); A[mods.index(base)]+=margin; j=A.argmax(0); span=sum(T[mods[j[w]]][w] for w in range(len(j)))
    return {m:T[m].sum(0) for m in mods},pick,T[pick].sum(0),span
if __name__=='__main__':
    T=lessons(); t0=time.time(); print(len(T),'songs',flush=True)
    if len(sys.argv)>1:
        H=[[t for t in T if fold(t[0])==h] for h in(0,1)]; J=[trees(H[1-h],h) for h in(0,1)]; print('fitted',round(time.time()-t0),'s',flush=True)
        for margin in(0,.01,.03,.06):
            G=collections.defaultdict(list)
            for h in(0,1):
                for t in H[h]:
                    if all((t[2]==m).any() for m in MODS): one,pick,got,span=choose(t,J[h],margin); G[t[1].split(':')[0]].append(([one[m] for m in MODS]+[got,span],pick,max(sc(one[m]) for m in MODS),sc(one[pick])))
            print(f'\nmargin {margin}: kind, songs | '+' '.join(MODS)+' | whole pick, span pick | best of each song | picked the best | picks'); tot=[]
            for k,v in sorted(G.items()):
                s=np.sum([x[0] for x in v],0); ce=np.sum([max(x[0][:3],key=sc) for x in v],0); tot.append((s,ce))
                print(f"{k:8}{len(v):5} | "+' '.join(f'{sc(x):6.1%}' for x in s[:3])+' | '+' '.join(f'{sc(x):6.1%}' for x in s[3:])+f' | {sc(ce):6.1%} | {np.mean([x[3]>=x[2]-1e-9 for x in v]):5.0%} |',dict(collections.Counter(x[1] for x in v)))
            print('mean of kinds   | '+' '.join(f'{np.mean([sc(s[j]) for s,_ in tot]):6.1%}' for j in range(3))+' | '+' '.join(f'{np.mean([sc(s[j]) for s,_ in tot]):6.1%}' for j in(3,4))+f' | {np.mean([sc(c) for _,c in tot]):6.1%}',flush=True)
    else: J=trees(T); pickle.dump(J,open(HERE+'judgep.pkl','wb')); print('judgep.pkl',os.path.getsize(HERE+'judgep.pkl'),'bytes',round(time.time()-t0),'s')
