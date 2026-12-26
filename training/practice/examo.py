"""exam3.py with the paper's step after a model:  examp.py <part> m.pkl m.pkl@<switch>,<lift> ..."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,os,pickle,numpy as np
src=open(CODE+'/practice/exam3.py').read(); head,main=src.split("if __name__=='__main__':")
exec(head)
from paperbars import carried
def load(ms):
    L={f:pickle.load(open(f,'rb')) for f in {m.split('@')[0] for m in ms}}; MS[:]=[(L[m.split('@')[0]],tuple(map(float,m.split('@')[1].split(','))) if '@' in m else (0,0)) for m in ms]
def judge(N,y,b,X=None,within=False):
    X=feats2(N,b) if X is None else X; o=[]; bb=(N[:,0]/b).astype(int); known=np.asarray(y).astype(int)>=0; y=np.asarray(y).astype(int)==1; sing=set(bb[y]); c=lambda k:f1(N,y,[i for i in k if (not within or bb[i] in sing) and known[i]]); said={}
    for m,(sw,lift) in MS:
        if id(m) not in said: said[id(m)]=m[1].predict_proba(ctx2(N,b,P1(m[0],X)))[:,1]
        o.append(c(path(N,carried(N[:,0],N[:,4],b,said[id(m)],sw,lift),.5,.05,0)))
    return o+[c(high(N))]
if __name__=='__main__': exec(main.replace('Pool(4','Pool(2').replace("for k,v in g.items(): v=np.array(v); s=v.sum(0);","for k,v in g.items(): v=np.array(v); s=v.sum(0); n=len(ms); pick=[max(range(n),key=lambda j:score(x[j])) for x in v]; print(f'{k:26} best of each song {score(sum(x[j] for x,j in zip(v,pick))):6.1%}  picked',np.bincount(pick,minlength=n).tolist());").replace('\n    ','\n'))
