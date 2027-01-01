"""Round 13: more trees, the first kinds of music weighing more, in both passes.  fit13.py halves|first|second <out.pkl> <base of the rows> <weight> [data.pkl ...]"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,pickle,time,gc,numpy as np
from fit11 import *
from fit12 import OLD,kinds
HALF=1_300_000; KEPT=5200   # rows a half learns from; versions of the later kinds the second pass sees
def big(n,leaves,seed): return HG(max_iter=n,learning_rate=.07,max_leaf_nodes=leaves,min_samples_leaf=60,l2_regularization=5,max_features=.25,random_state=seed,early_stopping=False)
def some(old,among,n,r):
    """Every row of the first kinds among these, and others up to n."""
    o=among[old[among]]; return np.sort(np.r_[o,r.permutation(among[~old[among]])[:n-len(o)]])
if __name__=='__main__':
    fit2.CAPS.update({k:1 for k in 'lied orch pdmx band duo pair few many lakh ens flat cho real words self'.split()}); t=time.time(); step,out,base,wt=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]); files=sys.argv[5:]; tick=lambda *a:print(step,*a,round(time.time()-t),'s',flush=True)
    y=np.load(base+'.y.npy'); n0,Y=int(y[0]),y[1:].astype(bool); r=np.random.default_rng(3)
    if step in('halves','first'):
        A=np.load(base+'.rows.npy',mmap_mode='r'); old=kinds(base)
        if step=='halves':
            half=[]
            for k,among in((0,np.arange(n0,len(Y))),(1,np.arange(n0))):
                w=some(old,among,HALF,r); half.append(big(640,48,k).fit(columns(A,w),Y[w],sample_weight=np.where(old[w],wt,1.))); gc.collect(); tick(k,len(w))
            pickle.dump(half,open(out+'.halves','wb'))
        else:
            w=some(old,np.arange(len(Y)),FULL,r); pickle.dump(big(900,63,2).fit(columns(A,w),Y[w],sample_weight=np.where(old[w],wt,1.)),open(out+'.first','wb')); tick(len(w))
    if step=='second':
        half=pickle.load(open(out+'.halves','rb')); T=pickle.load(open(base+'.songs','rb')); isold=np.array([d[1].split(':')[0] in OLD for d in T])
        keep=set(np.where(isold)[0])|set(r.permutation(np.where(~isold)[0])[:KEPT].tolist()); jobs=[]; i=0
        for f in files:
            for d in used(f):
                if i in keep: jobs.append((T[i][2],T[i][3],half[fold(d[0])].predict_proba(clean(d[5]))[:,1],T[i][4]))
                i+=1
            gc.collect()
        assert i==len(T); tick('said',len(jobs)); order=sorted(keep)
        with Pool(4) as q: C=q.map(around,jobs,chunksize=8)
        tick('around'); W=np.concatenate([np.full(len(T[i][5]),wt if isold[i] else 1.) for i in order])
        m2=HG(max_iter=500,learning_rate=.06,max_leaf_nodes=31,min_samples_leaf=80,l2_regularization=5,max_features=.4,random_state=0,early_stopping=False).fit(np.vstack(C),np.concatenate([T[i][5] for i in order]),sample_weight=W)
        pickle.dump((pickle.load(open(out+'.first','rb')),m2),open(out,'wb')); tick('done')
