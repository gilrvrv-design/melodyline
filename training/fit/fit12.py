"""A first pass with more trees and the first kinds of music weighing more:  fit12.py <out.pkl> <base of the rows> <trees> <leaves> <weight of the first kinds>"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,pickle,time,numpy as np
from fit11 import *
OLD={'pop','cmu','folk','rag','cla','real','words','self'}   # words: round 18 (tried/words), self: round 20 (tried/selflabel); no such records in round 14
def kinds(base):
    """Each row's kind, in the order the rows are kept on disk."""
    T=pickle.load(open(base+'.songs','rb')); K=np.concatenate([np.full(len(d[4]),d[1].split(':')[0] in OLD) for d in T]); F=np.concatenate([np.full(len(d[4]),fold(d[0]),np.int8) for d in T])
    return K[np.argsort(F,kind='stable')]
if __name__=='__main__':
    t=time.time(); out,base,n,leaves,wt=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5])
    y=np.load(base+'.y.npy'); Y=y[1:].astype(bool); A=np.load(base+'.rows.npy',mmap_mode='r'); old=kinds(base); r=np.random.default_rng(3)
    rest=r.permutation(np.where(~old)[0])[:FULL-int(old.sum())]; w=np.sort(np.r_[np.where(old)[0],rest]); X=columns(A,w)
    m=HG(max_iter=n,learning_rate=.07,max_leaf_nodes=leaves,min_samples_leaf=60,l2_regularization=5,max_features=.25,random_state=2,early_stopping=False).fit(X,Y[w],sample_weight=np.where(old[w],wt,1.))
    pickle.dump(m,open(out,'wb')); print('first',len(w),'rows',int(old.sum()),'old',round(time.time()-t),'s',flush=True)
