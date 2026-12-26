"""exam3.py for one model four ways: as it is (with the paper's step), all notes as one player, and whichever of the two lines has more evidence (mean, or sum).  examd.py <part> m.pkl"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,os,pickle,numpy as np
src=open(CODE+'/practice/exam3.py').read(); head,main=src.split("if __name__=='__main__':")
exec(head)
from paperbars import carried
def load(ms): MS[:]=[pickle.load(open(ms[0],'rb'))]*4
def judge(N,y,b,X=None,within=False):
    o=[]; bb=(N[:,0]/b).astype(int); known=np.asarray(y).astype(int)>=0; y=np.asarray(y).astype(int)==1; sing=set(bb[y]); c=lambda k:f1(N,y,[i for i in k if (not within or bb[i] in sing) and known[i]]); m=MS[0]
    def line(M,X):
        p=m[1].predict_proba(ctx2(M,b,P1(m[0],X)))[:,1]; p=carried(M[:,0],M[:,4],b,p,3,1.5); k=path(M,p,.5,.05,0); q=np.clip(p[k],1e-3,1-1e-3); e=np.log(q/(1-q)); return k,e.mean(),e.sum()
    M=N.copy(); M[:,4]=0; a=line(N,feats2(N,b) if X is None else X); d=line(M,feats2(M,b))
    return [c(a[0]),c(d[0]),c(a[0] if a[1]>=d[1] else d[0]),c(a[0] if a[2]>=d[2] else d[0]),c(high(N))]
if __name__=='__main__': exec(main.replace('Pool(4','Pool(3').replace('\n    ','\n'))
