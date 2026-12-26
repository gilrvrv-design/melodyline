"""Round 14 on music it learned from and on unseen music of the same kind, a third of the work a process: gap2.py <0|1|2> -> gap_<i>.pkl (run from ../sh)"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,os,pickle,glob,gc,collections,time,numpy as np
sys.path.insert(0,'.'); import exam3
from gap import PAIRS
OUT='../over/'; part=int(sys.argv[1]); t=time.time(); R=collections.defaultdict(list); n=0
K=pickle.load(open(OUT+'train.pkl','rb')); exam3.load(['m_r14.pkl']); c=collections.Counter(); J=[]
for d in K:
    c[d[1]]+=1
    if c[d[1]]<=30: J.append(('seen',d,d[1].split(':')[0] not in('pop','cla','rag')))
del K; gc.collect(); r=np.random.default_rng(15); want=set(PAIRS.values())
for f in sorted(glob.glob('exam*.pkl')):
    by=collections.defaultdict(list); [by[d[1]].append(d) for d in pickle.load(open(f,'rb')) if d[1] in want]
    for k,v in by.items(): J+=[('unseen',(v[i][0],k,*v[i][2:6]),True) for i in r.permutation(len(v))[:40]]
J=J[part::3]; gc.collect(); print(len(J),'to do',round(time.time()-t),'s',flush=True)
for j,(how,d,within) in enumerate(J):
    R[how,d[1]].append(exam3.judge(d[2],d[3],d[4],d[5],within)[0])
    if j%50==0: pickle.dump(dict(R),open(OUT+f'gap_{part}.pkl','wb')); print(j,round(time.time()-t),'s',flush=True)
pickle.dump(dict(R),open(OUT+f'gap_{part}.pkl','wb')); print('DONE',flush=True)
