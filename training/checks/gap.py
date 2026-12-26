"""Round 14 on music it learned from and on unseen music of the same kind: gap.py -> gap.log (run from ../sh)"""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,os,pickle,glob,gc,collections,time,numpy as np
sys.path.insert(0,'.'); import fit2,exam3; from fit11 import used; from base import score
fit2.CAPS.update({k:1 for k in 'lied orch pdmx band duo pair few many lakh ens flat cho real'.split()})
PAIRS={'cho:bach':'cho:bach','ens:lied':'ens:lied','ens:orch':'ens:orch','ens:rag':'ens:rag','ens:cla':'ens:classical','flat:band':'flat:band','lakh:band':'lakh:band','lakh:few':'lakh:few','band:p':'band:e','duo:pass':'duo:pass','duo:plain':'duo:plain','pair:pass':'pair:pass','many:version':'many:version',
 **{f'{a}:{h}':f'{a}:{h}' for a in('lied','orch') for h in('plain','phrase','bar','thin','second')},'pop:plain':'pop:plain','pop:bar':'pop:bar','pop:note':'pop:note','cla:one':'classical:one','cla:shared':'classical:shared','cla:fills':'classical:fills','rag:one':'rag:one','rag:shared':'rag:shared','rag:fills':'rag:fills'}
if __name__=='__main__':
    OUT='../over/'; t=time.time(); say=lambda *a:print(*a,round(time.time()-t),'s',flush=True)
    if not os.path.exists(OUT+'train.pkl'):
        T=pickle.load(open('m_r14.pkl.songs','rb')); r=np.random.default_rng(14); by=collections.defaultdict(list); [by[d[1]].append(i) for i,d in enumerate(T)]; pick={int(i) for k in PAIRS for i in r.permutation(by[k])[:60]}; n=len(T); del T; gc.collect(); K=[]; i=0
        for f in 'd.pkl d2.pkl d5.pkl d6.pkl d8.pkl'.split()+sorted(glob.glob('d9_*.pkl'))+sorted(glob.glob('d10_*.pkl'))+sorted(glob.glob('d14_*.pkl')):
            for d in used(f):
                if i in pick: K.append(tuple(d[:6]))
                i+=1
            gc.collect(); say(f,len(K))
        assert i==n,(i,n); pickle.dump(K,open(OUT+'train.pkl','wb'),4)
    K=pickle.load(open(OUT+'train.pkl','rb')); exam3.load(['m_r14.pkl']); R=collections.defaultdict(list)
    for j,d in enumerate(K):
        R['seen',d[1]].append(exam3.judge(d[2],d[3],d[4],d[5],d[1].split(':')[0] not in('pop','cla','rag'))[0])
        if j%100==0: say('seen',j,len(K))
    del K; gc.collect(); r=np.random.default_rng(15); want=set(PAIRS.values())
    for f in sorted(glob.glob('exam*.pkl')):
        E=[d for d in pickle.load(open(f,'rb')) if d[1] in want]; by=collections.defaultdict(list); [by[d[1]].append(d) for d in E]
        for k,v in by.items():
            for i in r.permutation(len(v))[:100]: d=v[i]; R['unseen',k].append(exam3.judge(d[2],d[3],d[4],d[5],True)[0])
            say('unseen',k)
        del E,by; gc.collect()
    pickle.dump(dict(R),open(OUT+'gap.pkl','wb'))
    for a,b in PAIRS.items():
        s=R.get(('seen',a)); u=R.get(('unseen',b)); f=lambda v:score(np.array(v).sum(0)) if v else float('nan'); print(f"{a:14}{len(s or []):4} {f(s):6.1%} | {b:18}{len(u or []):4} {f(u):6.1%}",flush=True)
