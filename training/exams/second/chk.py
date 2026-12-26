import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import sys,pickle,collections,numpy as np
from mp import *
gr=lambda p,k=8:(lambda iv:{tuple(iv[i:i+k]) for i in range(len(iv)-k+1) if len(set(iv[i:i+k]))>2})(np.diff(p).astype(int))
U=pickle.load(open('../../final/used.pkl','rb')); idx=collections.defaultdict(list); [idx[g].append(j) for j,s in enumerate(U) for g in s]; ok=[]
for k in P:
    s=gr(known(k)[:,2]); c=collections.Counter(j for g in s for j in idx.get(g,())); m=max(c.values(),default=0); print(f'{k:14} notes {len(known(k)):4} runs {len(s):4} most shared with one used song {m:4} ({m/max(1,len(s)):.0%})'); ok+= [k] if m<=.2*len(s) or (len(s)<12 and m<=2) else []
print(len(ok),' '.join(ok)); open('ok.txt','w').write(' '.join(ok))
