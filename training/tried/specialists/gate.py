"""The gate: what kind of music a piece is, told from its notes alone (``clues``), as the chances of K (keyboard: one or two
parts), B (a band with a singer), E (an ensemble with no singer).  gate.py  -> learns it (gate.npz) and says how right it is."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import numpy as np
TYPES='KBE'; WIN=64
def clues(start,dur,pitch,player):
    """Numbers about a whole piece that do not depend on its key, tempo or the unit of its times."""
    start,dur,pitch,player=(np.asarray(x,float) for x in(start,dur,pitch,player)); end=start+dur; a,z=start.min(),end.max(); L=max(z-a,1e-9)
    ps=np.unique(player); P=len(ps); n=len(start); med=max(np.median(dur),1e-9); R=[]; act=np.zeros((P,WIN),bool)
    for k,p in enumerate(ps):
        m=player==p; s,e,q=start[m],end[m],pitch[m]; o=np.argsort(s,kind='stable'); s,e,q=s[o],e[o],q[o]
        held=np.maximum.accumulate(e)[:-1]; over=np.r_[False,(s[1:]<held-.02*med)]   # starts while an earlier note of its own still sounds
        together=np.r_[False,np.abs(np.diff(s))<1e-6]
        w0=np.clip(((s-a)/L*WIN).astype(int),0,WIN-1); w1=np.clip(((e-a)/L*WIN).astype(int),0,WIN-1)
        for i,j in zip(w0,w1): act[k,i:j+1]=True
        R.append((m.sum()/n,over.mean(),together.mean(),q.mean(),q.std(),np.percentile(q,90)-np.percentile(q,10),act[k].mean(),np.median(e-s)/med,np.abs(np.diff(q)).mean() if len(q)>1 else 0))
    R=np.array(R); share,over,tog,mean,std,rng,cov,ln,step=R.T; lo,hi=mean.argmin(),mean.argmax(); big=share.argmax(); one=over<.1; busy=act.sum(0)
    return np.array([P,np.log(P),P==1,P==2,P==3,P>=4,P>=6,np.log(n),one.sum(),one.mean(),(over>.4).sum(),share.max(),share[one].sum(),
        mean[lo],over[lo],cov[lo],share[lo],ln[lo],step[lo],mean[hi],over[hi],cov[hi],share[hi],step[hi],over[big],cov[big],mean[big],
        mean.std(),mean.max()-mean.min(),cov.mean(),cov.min(),cov.max(),cov.std(),busy.mean()/P,(busy==1).mean(),(busy>=min(P,3)).mean(),busy.max()/P,
        over.mean(),over.max(),tog.mean(),std.mean(),rng.mean(),rng.max(),step.mean(),step.min(),ln.std(),pitch.std(),np.percentile(pitch,95)-np.percentile(pitch,5),
        float((mean<48).any()),float(((mean<50)&one).any()),(cov>.8).sum(),(cov<.3).sum()],float)
def kind_type(k):
    h=k.split(':')[0]
    if h in('pop','cmu','folk','rag','cla','pdmx','duo','pair','lied','flat','orch') or k in('lakh:few','real:few'): return 0
    if h in('band','many') or k=='lakh:band': return 1
    if h in('ens','cho'): return 2
    return -1
class Gate:
    """Three small sets of trees, one a type against the others; their chances made to add to one."""
    def __init__(s,z):
        from melodyline.trees import Trees
        s.T=[Trees.kept(z,t) for t in TYPES]
    def chances(s,start,dur,pitch,player):
        v=np.array([t.chance(clues(start,dur,pitch,player)[None])[0] for t in s.T]); return v/v.sum()
if __name__=='__main__':
    import pickle,sys,hashlib,collections,glob
    from sklearn.ensemble import HistGradientBoostingClassifier as HG
    S=WORK+'/sh/'; sys.path[:0]=[DUET+'/experiments/melody',SRC]; from keep_trees import arrays
    fold=lambda i:int(hashlib.md5(str(i).encode()).hexdigest(),16)%2
    I=collections.defaultdict(list); [I[x[1]].append(x) for x in pickle.load(open(S+'../real/info.pkl','rb'))]
    def real_type(d):
        P=len(np.unique(d[2][:,4])); c=[x for x in I[d[0]] if x[3]==P] or I[d[0]]
        return -1 if not c else 1 if c[0][4] else 2 if P>=3 else 0
    T=pickle.load(open(S+'m_r14.pkl.songs','rb')); X=[];Y=[];F=[];K=[]
    for d in T:
        t=real_type(d) if d[1][:4]=='real' else kind_type(d[1])
        if t<0: continue
        N=d[2]; X.append(clues(N[:,0],N[:,1],N[:,2],N[:,4])); Y.append(t); F.append(fold(d[0])); K.append(d[1])
    X=np.array(X);Y=np.array(Y);F=np.array(F); real=np.array([k[:4]=='real' for k in K]); w=np.where(real,5.,1.)/np.bincount(Y)[Y]*len(Y)/3
    def fit(m): return [HG(max_iter=80,learning_rate=.08,max_leaf_nodes=8,min_samples_leaf=30,l2_regularization=3,random_state=t,early_stopping=False).fit(X[m],Y[m]==t,sample_weight=w[m]) for t in range(3)]
    said=lambda M,A:np.array([m.predict_proba(A)[:,1] for m in M]).T
    hit=np.zeros(len(Y),bool)
    for k in(0,1): hit[F==k]=said(fit(F!=k),X[F==k]).argmax(1)==Y[F==k]
    print('songs',len(Y),dict(zip(TYPES,np.bincount(Y).tolist())),'right, each half told by the other: %.1f%%'%(100*hit.mean()),{TYPES[t]:round(100*hit[Y==t].mean(),1) for t in range(3)})
    g=collections.defaultdict(list); [g[k.split(':')[0]].append(h) for k,h in zip(K,hit)]; print({k:round(100*np.mean(v)) for k,v in g.items()})
    print('real versions by type',{TYPES[t]:(int((real&(Y==t)).sum()),round(100*hit[real&(Y==t)].mean())) for t in range(3)})
    M=fit(np.ones(len(Y),bool)); np.savez_compressed(S+'../moe/gate.npz',**{f'{TYPES[t]}.{k}':v for t in range(3) for k,v in arrays(M[t]).items()}); G=Gate(np.load(S+'../moe/gate.npz'))
    for f in('exam3','exam5','exam6','exam8','exam9','exam10'):
        g=collections.defaultdict(list)
        for d in pickle.load(open(S+f+'.pkl','rb')):
            N=d[2]; p=G.chances(N[:,0],N[:,1],N[:,2],N[:,4]); g[d[1]].append(p)
        for k,v in g.items(): v=np.array(v); t=kind_type(k); print(f'{f:7}{k:16}{len(v):4}  K %.2f B %.2f E %.2f'%tuple(v.mean(0)),'' if t<0 else ' right %.0f%%'%(100*(v.argmax(1)==t).mean()))
