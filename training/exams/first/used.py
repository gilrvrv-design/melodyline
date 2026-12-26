"""The melodies of every song used so far (practice and exams), as runs of 8 steps: used.pkl = a list of sets."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import glob,pickle,sys,gc,numpy as np
gr=lambda p,k=8:(lambda iv:{tuple(iv[i:i+k]) for i in range(len(iv)-k+1) if len(set(iv[i:i+k]))>2})(np.diff(p).astype(int))
S={}
for f in sorted(glob.glob('../sh/d*.pkl')+glob.glob('../sh/exam*.pkl')):
    if 'duo.pkl' in f: continue
    try:
        for d in pickle.load(open(f,'rb')):
            N=np.asarray(d[2]); y=np.asarray(d[3]).astype(int)==1; o=np.argsort(N[y][:,0],kind='stable'); S.setdefault((f[6:9],d[0]),set()).update(gr(N[y][o][:,2]))
    except Exception as e: print(f,repr(e)[:100],flush=True)
    gc.collect(); print(f,len(S),flush=True)
pickle.dump(list(S.values()),open('used.pkl','wb'))
