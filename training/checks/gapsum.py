import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,pickle,collections,numpy as np
sys.path[:0]=['../sh']; from base import score
PAIRS={'cho:bach':'cho:bach','ens:lied':'ens:lied','ens:orch':'ens:orch','ens:rag':'ens:rag','ens:cla':'ens:classical','flat:band':'flat:band','lakh:band':'lakh:band','lakh:few':'lakh:few','band:p':'band:e','duo:pass':'duo:pass','duo:plain':'duo:plain','pair:pass':'pair:pass','many:version':'many:version',**{f'{a}:{h}':f'{a}:{h}' for a in('lied','orch') for h in('plain','phrase','bar','thin','second')},'pop:plain':'pop:plain','pop:bar':'pop:bar','pop:note':'pop:note','cla:one':'classical:one','cla:shared':'classical:shared','cla:fills':'classical:fills','rag:one':'rag:one','rag:shared':'rag:shared','rag:fills':'rag:fills'}
LOG={'pop:plain':(50,.992),'pop:bar':(50,.988),'pop:note':(50,.968),'rag:one':(6,.984),'classical:one':(30,.940),'rag:shared':(6,.986),'classical:shared':(30,.961),'rag:fills':(6,.986),'classical:fills':(30,.959)}
R=collections.defaultdict(list)
for i in range(3):
    for k,v in pickle.load(open(f'gap_{i}.pkl','rb')).items(): R[k]+=v
f=lambda v:score(np.array(v).sum(0)); G=[]
for a,b in PAIRS.items():
    s=R.get(('seen',a)); u=R.get(('unseen',b))
    if not s: continue
    n,us=(len(u),f(u)) if u else LOG.get(b,(0,float('nan'))); G.append(f(s)-us); print(f"{a:13}{len(s):3} {f(s):6.1%} | {b:17}{n:4} {us:6.1%} | gap {f(s)-us:+6.1%}")
print('mean gap %.1f points, median %.1f'%(100*np.nanmean(G),100*np.nanmedian(G)))
