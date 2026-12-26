"""The lines a judge chooses among, and the ones it learns from."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,os,pickle,hashlib,numpy as np
S=WORK+'/'; sys.path[:0]=[S+'sh',S+'judge']; os.chdir(S+'sh')
import warnings; warnings.filterwarnings('ignore')
from fit2 import ctx2,P1,path
from paperbars import carried
from lines import Piece,seen,right,W
fold=lambda i:int(hashlib.md5(str(i).encode()).hexdigest(),16)%2
M={}
def load(halves=True):
    M['now']=pickle.load(open('m_new.pkl','rb')); M['r14']=pickle.load(open('m_r14.pkl','rb'))
    if halves: M['half']=pickle.load(open('m_r14.pkl.halves','rb'))
    if os.environ.get('JUDGE16') and os.path.exists('m_r16.pkl'): M['r16']=pickle.load(open('m_r16.pkl','rb'))
line=lambda N,q:np.array(sorted(path(N,q,.5,.05,0)),int)
def top_of(N,k):
    """The highest note at each onset among the notes ``k``."""
    t={}
    for i in k:
        g=round(N[i,0]*12)
        if g not in t or N[t[g],2]<N[i,2]: t[g]=i
    return np.array(sorted(t.values()),int)
def said(N,b,X,first=None):
    """Each model's chances: today's, round 14's (its first trees, or ``first`` in their place), and round 16's if there."""
    x=np.nan_to_num(X,nan=-99); o={}; a=P1(M['now'][0],x); o['now1']=a; o['now']=M['now'][1].predict_proba(ctx2(N,b,a))[:,1]
    a=(first or M['r14'][0]).predict_proba(x)[:,1]; o['r1']=a; o['r14']=M['r14'][1].predict_proba(ctx2(N,b,a))[:,1]
    if 'r16' in M and first is None: o['r16']=M['r16'][1].predict_proba(ctx2(N,b,P1(M['r16'][0],x)))[:,1]
    return o
def chosen(N,b,q):
    """The lines to choose among, by name."""
    o={'now':line(N,q['now']),'r14':line(N,q['r14']),'paper':line(N,carried(N[:,0],N[:,4],b,q['r14'],3,1.5))}
    if 'r16' in q: o['r16']=line(N,q['r16']); o['paper16']=line(N,carried(N[:,0],N[:,4],b,q['r16'],3,1.5))
    return o
def stitched(P,a,b,take):
    """Line ``a`` with the windows ``take`` from line ``b``."""
    return np.array(sorted(set(a[~take[P.w[a]]])|set(b[take[P.w[b]]])),int)
def learned(a):
    """A song's lines to learn from: (id, kind, notes, answers, bar, the lines by name)."""
    i,kind,N,y,b,X,seed=a; r=np.random.default_rng(seed); y=np.asarray(y).astype(int); P=Piece(N,b); q=said(N,b,X,M['half'][fold(i)]); C=chosen(N,b,q)
    C['now1']=line(N,q['now1']); C['r1']=line(N,q['r1']); C['high']=top_of(N,range(len(N))); C['true']=np.where(y==1)[0]
    for k in np.argsort(-np.bincount(P.c))[:5]: C[f'p{k}']=top_of(N,np.where(P.c==k)[0])
    names=list(C); mods=['now','r14','paper']
    for j in range(2): u,v=r.choice(mods,2,replace=False); C[f'mix{j}']=stitched(P,C[u],C[v],r.random(P.nw)<.4)
    for j in range(2): C[f'hurt{j}']=stitched(P,C['true'],C[names[int(r.integers(len(names)))]],r.random(P.nw)<.3)
    return i,kind,N,y.astype(np.int8),b,{k:np.asarray(v,np.int32) for k,v in C.items()}
