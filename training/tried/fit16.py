"""Round 16: round 14's rows and the short pieces (d15_*.pkl) beside them.  fit15.py halves|first|second <out.pkl> <base of the rows> <weight> [data.pkl ...]"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,pickle,time,gc,glob,numpy as np
from fit11 import *
from fit12 import OLD,kinds
from fit13 import big,some,HALF,KEPT
def short():
    """The short pieces: their clues, answers and halves, and the pieces themselves."""
    D=[d for f in sorted(glob.glob('d15_2.pkl')+glob.glob('d16_*.pkl')) for d in pickle.load(open(f,'rb'))]; ok=[np.asarray(d[3])>=0 for d in D]
    return D,np.vstack([clean(d[5][k]) for d,k in zip(D,ok)]),np.concatenate([np.asarray(d[3])[k]==1 for d,k in zip(D,ok)]),np.concatenate([np.full(int(k.sum()),fold(d[0])) for d,k in zip(D,ok)])
def table(A,w,E):
    """The rows ``w`` of the table on disk and the rows E after them."""
    X=np.empty((len(w)+len(E),A.shape[1]),np.float64,order='F')
    for c in range(0,A.shape[1],16): X[:len(w),c:c+16]=A[w,c:c+16]; X[len(w):,c:c+16]=E[:,c:c+16]
    return X
if __name__=='__main__':
    fit2.CAPS.update({k:1 for k in 'lied orch pdmx band duo pair few many lakh ens flat cho real'.split()}); t=time.time(); step,out,base,wt=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]); files=sys.argv[5:]; tick=lambda *a:print(step,*a,round(time.time()-t),'s',flush=True)
    y=np.load(base+'.y.npy'); n0,Y=int(y[0]),y[1:].astype(bool); r=np.random.default_rng(3); D,E,EY,EF=short()
    if step in('halves','first'):
        A=np.load(base+'.rows.npy',mmap_mode='r'); old=kinds(base)
        def fit(among,e,n,leaves,seed,rows):
            w=some(old,among,rows-int(e.sum()),r); return big(n,leaves,seed).fit(table(A,w,E[e]),np.r_[Y[w],EY[e]],sample_weight=np.r_[np.where(old[w],wt,1.),np.full(int(e.sum()),wt)])
        if step=='halves':
            half=[]
            for k,among in((0,np.arange(n0,len(Y))),(1,np.arange(n0))): half.append(fit(among,EF!=k,640,48,k,HALF)); gc.collect(); tick(k)
            pickle.dump(half,open(out+'.halves','wb'))
        else: pickle.dump(fit(np.arange(len(Y)),np.ones(len(EY),bool),900,63,2,FULL),open(out+'.first','wb')); tick(len(EY),'short rows')
    if step=='second':
        half=pickle.load(open(out+'.halves','rb')); T=pickle.load(open(base+'.songs','rb')); isold=np.array([d[1].split(':')[0] in OLD for d in T])
        keep=set(np.where(isold)[0])|set(r.permutation(np.where(~isold)[0])[:KEPT].tolist()); jobs=[]; i=0
        for f in files:
            for d in used(f):
                if i in keep: jobs.append((T[i][2],T[i][3],half[fold(d[0])].predict_proba(clean(d[5]))[:,1],T[i][4]))
                i+=1
            gc.collect()
        assert i==len(T); order=sorted(keep); ys=[T[i][5] for i in order]; W=[np.full(len(T[i][5]),wt if isold[i] else 1.) for i in order]
        for d in D: j=np.where(np.asarray(d[3])>=0)[0]; jobs.append((d[2],d[4],half[fold(d[0])].predict_proba(clean(d[5]))[:,1],j)); ys.append(np.asarray(d[3])[j]==1); W.append(np.full(len(j),wt))
        tick('said',len(jobs))
        with Pool(4) as q: C=q.map(around,jobs,chunksize=8)
        tick('around'); m2=HG(max_iter=500,learning_rate=.06,max_leaf_nodes=31,min_samples_leaf=80,l2_regularization=5,max_features=.4,random_state=0,early_stopping=False).fit(np.vstack(C),np.concatenate(ys),sample_weight=np.concatenate(W))
        pickle.dump((pickle.load(open(out+'.first','rb')),m2),open(out,'wb')); tick('done')
