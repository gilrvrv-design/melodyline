"""exam3.py with mixtures among the models:  examm.py <part> <model.pkl | mix[:sure[:K=..pkl]]> ...   (run from sh/)"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,os,pickle,numpy as np
HERE=WORK+'/'; os.chdir(HERE+'sh'); sys.path[:0]=[HERE+'sh',HERE+'moe']
src=open(CODE+'/practice/exam3.py').read(); head,main=src.split("if __name__=='__main__':")
exec(head)
from gate import Gate,TYPES; from moemix import weights
PK={'G':'m_r14.pkl','K':'m_new.pkl','B':HERE+'moe/m_B.pkl','E':HERE+'moe/m_E.pkl'}
def load(ms):
    MS[:]=[]
    for m in ms:
        if not m.startswith('mix'): MS.append(pickle.load(open(m,'rb'))); continue
        f=dict(PK); f.update(dict(x.split('=') for x in m.split(':')[2:])); MS.append(({k:pickle.load(open(v,'rb')) for k,v in f.items() if v},float(m.split(':')[1]) if ':' in m else 1.,Gate(np.load(HERE+'moe/gate.npz'))))
def said(m,N,b,X):
    if not isinstance(m[0],dict): return m[1].predict_proba(ctx2(N,b,P1(m[0],X)))[:,1]
    M,sure,g=m; w=weights(g.chances(N[:,0],N[:,1],N[:,2],N[:,4]),sure); L=0; W=0
    for k in M:
        if w[k]>0: q=np.clip(said(M[k],N,b,X),1e-6,1-1e-6); L=L+w[k]*np.log(q/(1-q)); W+=w[k]
    return 1/(1+np.exp(-L/W))
def judge(N,y,b,X=None,within=False):
    X=feats2(N,b) if X is None else X; o=[]; bb=(N[:,0]/b).astype(int); known=np.asarray(y).astype(int)>=0; y=np.asarray(y).astype(int)==1; sing=set(bb[y]); c=lambda k:f1(N,y,[i for i in k if (not within or bb[i] in sing) and known[i]])
    for m in MS: o.append(c(path(N,said(m,N,b,X),.5,.05,0)))
    return o+[c(high(N))]
if __name__=='__main__': exec(main.replace('Pool(4','Pool(2').replace('\n    ','\n'))
