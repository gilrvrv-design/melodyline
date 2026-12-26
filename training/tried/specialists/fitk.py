"""A specialist: the two passes learned from some kinds of music alone.  fitk.py halves|first|second <B|E> ; reads sh/m_r14.pkl.{rows.npy,y.npy,songs}, keeps m_<S>.pkl(.halves,.first) here."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,os,pickle,time,gc,glob
HERE=WORK+'/'; os.chdir(HERE+'sh'); sys.path.insert(0,HERE+'sh')
import numpy as np, fit2
from fit11 import *
BASE='m_r14.pkl'; KEPT=3000
SETS={'B':lambda k:k.split(':')[0] in('band','many') or k in('lakh:band','real:mid','real:many'),
      'E':lambda k:k.split(':')[0] in('ens','cho','orch') or k in('real:mid','real:many'),
      'K':lambda k:k.split(':')[0] in('pop','cmu','folk','rag','cla','pdmx','duo','pair','lied') or k in('lakh:few','real:few')}
def big(n,leaves,seed): return HG(max_iter=n,learning_rate=.07,max_leaf_nodes=leaves,min_samples_leaf=60,l2_regularization=5,max_features=.25,random_state=seed,early_stopping=False)
if __name__=='__main__':
    fit2.CAPS.update({k:1 for k in 'lied orch pdmx band duo pair few many lakh ens flat cho real'.split()})
    t=time.time(); step,s=sys.argv[1:3]; out=HERE+'moe/m_'+s+'.pkl'; tick=lambda *a:print(s,step,*a,round(time.time()-t),'s',flush=True); mine=SETS[s]
    T=pickle.load(open(BASE+'.songs','rb')); y=np.load(BASE+'.y.npy'); n0,Y=int(y[0]),y[1:].astype(bool)
    if step in('halves','first'):
        F=np.concatenate([np.full(len(d[4]),fold(d[0]),np.int8) for d in T]); o=np.argsort(F,kind='stable')
        K=np.concatenate([np.full(len(d[4]),mine(d[1])) for d in T])[o]; W=np.concatenate([np.full(len(d[4]),4. if d[1][:4]=='real' else 1.) for d in T])[o]; del T; gc.collect()
        A=np.load(BASE+'.rows.npy',mmap_mode='r'); rows=np.where(K)[0]
        if step=='halves':
            half=[]
            for k,w in((0,rows[rows>=n0]),(1,rows[rows<n0])): half.append(big(250,48,k).fit(columns(A,w),Y[w],sample_weight=W[w])); gc.collect(); tick(k,len(w))
            pickle.dump(half,open(out+'.halves','wb'))
        else: pickle.dump(big(450,48,2).fit(columns(A,rows),Y[rows],sample_weight=W[rows]),open(out+'.first','wb')); tick(len(rows))
    if step=='second':
        half=pickle.load(open(out+'.halves','rb')); r=np.random.default_rng(3); ix=np.array([i for i,d in enumerate(T) if mine(d[1])]); real=[i for i in ix if T[i][1][:4]=='real']
        keep=set(real)|set(r.permutation([i for i in ix if T[i][1][:4]!='real'])[:KEPT].tolist()); jobs=[]; i=0
        for f in 'd.pkl d2.pkl d5.pkl d6.pkl d8.pkl'.split()+sorted(glob.glob('d9_*.pkl'))+sorted(glob.glob('d10_*.pkl'))+sorted(glob.glob('d14_*.pkl')):
            for d in used(f):
                if i in keep: assert T[i][0]==d[0] and T[i][1]==d[1]; jobs.append((T[i][2],T[i][3],half[fold(d[0])].predict_proba(clean(d[5]))[:,1],T[i][4]))
                i+=1
            gc.collect()
        assert i==len(T),(i,len(T)); tick('said',len(jobs)); order=sorted(keep)
        with Pool(3) as q: C=q.map(around,jobs,chunksize=8)
        tick('around'); W=np.concatenate([np.full(len(T[i][5]),4. if T[i][1][:4]=='real' else 1.) for i in order])
        m2=HG(max_iter=350,learning_rate=.06,max_leaf_nodes=31,min_samples_leaf=80,l2_regularization=5,max_features=.4,random_state=0,early_stopping=False).fit(np.vstack(C),np.concatenate([T[i][5] for i in order]),sample_weight=W)
        pickle.dump((pickle.load(open(out+'.first','rb')),m2),open(out,'wb')); tick('done')
