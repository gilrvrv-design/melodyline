"""Handed-over pieces: 6 to 16 bars cut from songs of two players or more, where for a bar or a few two players change places (the melody passes to another player and back), and for a bar or two one player is left alone. The answers stay with the notes. d16_<n>.pkl, kinds hand:<kind>."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))  # training/
from work import CODE,DUET,SRC,WORK
import warnings; warnings.filterwarnings('ignore')
import pickle,sys,glob,numpy as np
from multiprocessing import Pool
from base import feats2
def cut(a):
    i,kind,N,y,b,seed=a; r=np.random.default_rng(seed); bars=int(N[-1,0]//b)+1; n=int(r.integers(6,17))
    if bars<=n or len(np.unique(N[:,4]))<2: return None
    for _ in range(8):
        t=b*int(r.integers(0,bars-n)); w=(N[:,0]>=t)&(N[:,0]<t+n*b); m=y[w]
        if (m==1).sum()>=10 and (m==0).sum()>=6 and len(np.unique(N[w,4]))>=2: break
    else: return None
    M=N[w].copy(); M[:,0]-=t; M[:,1]=np.minimum(M[:,1],n*b-M[:,0]); M[:,4]=np.unique(M[:,4],return_inverse=True)[1]; bar=(M[:,0]//b).astype(int); keep=np.ones(len(M),bool); at=int(r.integers(0,3))
    while at<n:
        ln=int(r.integers(1,4)); s=(bar>=at)&(bar<at+ln)&keep; here=np.unique(M[s,4])
        if len(here):
            if r.random()<.65 and len(np.unique(M[:,4]))>1:      # two players change places
                who=M[s&(m==1),4]; p=np.bincount(who.astype(int)).argmax() if len(who) else r.choice(here); q=r.choice([x for x in np.unique(M[:,4]) if x!=p]); was=M[:,4].copy(); M[s&(was==p),4]=q; M[s&(was==q),4]=p
            else:                                                 # one player alone
                p=r.choice(here); keep&=~(s&(M[:,4]!=p))
        at+=ln+int(r.integers(1,5))
    M,m=M[keep],m[keep]
    if (m==1).sum()<8 or (m==0).sum()<4: return None
    M[:,4]=np.unique(M[:,4],return_inverse=True)[1]
    return i,'hand:'+kind.split(':')[0],M,m,b,feats2(M,b).astype(np.float32)
if __name__=='__main__':
    files=sorted(glob.glob('d.pkl')+glob.glob('d2.pkl')+glob.glob('d5.pkl')+glob.glob('d6.pkl')+glob.glob('d8.pkl')+glob.glob('d10_*.pkl')+glob.glob('d14_*.pkl')); r=np.random.default_rng(16); out=[]; k=0; rows=0
    with Pool(3) as p:
        for f in files:
            share=.5 if f in('d.pkl','d2.pkl','d8.pkl') or f[:3]=='d14' else .12; jobs=[(d[0],d[1],np.asarray(d[2],float),np.asarray(d[3]).astype(int),d[4],int(r.integers(1<<30))) for d in pickle.load(open(f,'rb')) if d[1][:3]!='dev' and r.random()<share]
            new=[x for x in p.map(cut,jobs,chunksize=16) if x]; rows+=sum(len(x[3]) for x in new); out+=new; print(f,len(jobs),len(new),rows,flush=True)
            while len(out)>=1500: pickle.dump(out[:1500],open(f'd16_{k}.pkl','wb'),4); out=out[1500:]; k+=1
    pickle.dump(out,open(f'd16_{k}.pkl','wb'),4); print('BUILT',flush=True)
